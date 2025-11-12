# import boto3
# import os
# from flask import Flask, render_template, request, send_file
# from dotenv import load_dotenv
# import google.generativeai as genai
# from werkzeug.utils import secure_filename
# from PIL import Image
# import json, re
# import csv
# from io import StringIO
# from datetime import datetime

# # Load environment variables
# load_dotenv()
# # Configure AWS S3 client
# s3 = boto3.client(
#     's3',
#     aws_access_key_id=os.getenv("AWS_ACCESS_KEY_ID"),
#     aws_secret_access_key=os.getenv("AWS_SECRET_ACCESS_KEY"),
#     region_name='ap-south-1'  # Your AWS region (Asia Pacific - Mumbai)
# )


# # Configure Gemini API
# genai.configure(api_key=os.getenv("GEMINI_API_KEY"))

# # Flask app setup
# app = Flask(__name__)
# app.config['UPLOAD_FOLDER'] = 'uploads'
# os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

# # Store last extracted data in session-like variable (for demo purposes)
# last_extracted_data = None


# def extract_fields_from_image(image_path):
#     """
#     Sends image to Gemini API and returns extracted key-value pairs.
#     """
    
#     try:
#         model = genai.GenerativeModel("gemini-2.0-flash-exp")
#     except Exception:
#         try:
#             model = genai.GenerativeModel("gemini-1.5-flash")
#         except Exception:
#             model = genai.GenerativeModel("gemini-pro-vision")

#     prompt = """
# Extract only the transaction table and key details from this bank statement image.

# Return the result as a JSON object with the following structure:
# {
#   "account_holder_name": "",
#   "account_number": "",
#   "statement_period": "",
#   "transactions": [
#     {
#       "date": "",
#       "description": "",
#       "payment": "",
#       "amount": "",
#       "balance": ""
#     }
#   ]
# }
# handle cases where payment is written instead of debit and amount for credits
# Include only transaction rows and fill missing fields as empty strings.
# """

#     # Open image directly instead of uploading
#     img = Image.open(image_path)
#     response = model.generate_content([prompt, img])

#     try:
#         text = response.text.strip()
#         json_text = re.search(r'\{.*\}', text, re.DOTALL)
#         if json_text:
#             data = json.loads(json_text.group())
#         else:
#             data = {"Error": "No structured data found."}
#     except Exception as e:
#         data = {"Error": str(e), "raw_response": text if 'text' in locals() else "No response"}

#     return data


# @app.route("/", methods=["GET", "POST"])
# def index():
#     global last_extracted_data
#     extracted_data = None

#     if request.method == "POST":
#         file = request.files.get("image")
#         if file:
#             filename = secure_filename(file.filename)
#             filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
#             file.save(filepath)

#             extracted_data = extract_fields_from_image(filepath)
#             last_extracted_data = extracted_data  # Store for CSV download

#     return render_template("index.html", data=extracted_data)

# def upload_to_s3(file_obj, bucket_name, object_name):
#     """
#     Uploads a file-like object (BytesIO) to AWS S3.
#     """
#     try:
#         s3.upload_fileobj(file_obj, bucket_name, object_name)
#         print(f"✅ Uploaded successfully to S3: s3://{bucket_name}/{object_name}")
#     except Exception as e:
#         print(f"❌ Error uploading to S3: {e}")


# @app.route("/download_csv")
# def download_csv():
#     global last_extracted_data
    
#     if not last_extracted_data or 'Error' in last_extracted_data:
#         return "No data available to download", 400

#     from io import BytesIO, StringIO
#     import tempfile

#     csv_content = StringIO()
#     writer = csv.writer(csv_content)

#     # Write account information
#     writer.writerow(['Account Information'])
#     writer.writerow(['Account Holder', last_extracted_data.get('account_holder_name', '')])
#     writer.writerow(['Account Number', last_extracted_data.get('account_number', '')])
#     writer.writerow(['Statement Period', last_extracted_data.get('statement_period', '')])
#     writer.writerow([])

#     # Write transaction headers
#     writer.writerow(['Date', 'Description', 'Payment', 'Amount', 'Balance'])

#     for txn in last_extracted_data.get('transactions', []):
#         writer.writerow([
#             txn.get('date', ''),
#             txn.get('description', ''),
#             txn.get('payment', ''),
#             txn.get('amount', ''),
#             txn.get('balance', '')
#         ])

#     # Convert CSV text to bytes
#     csv_bytes = csv_content.getvalue().encode('utf-8')
#     output = BytesIO(csv_bytes)

#     # Filename
#     timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
#     filename = f"bank_statement_{timestamp}.csv"

#     # 🔹 Upload to AWS S3 using a COPY of the stream
#     s3_stream = BytesIO(csv_bytes)  # duplicate to avoid closing original
#     upload_to_s3(s3_stream, "cc-project-csv-store", filename)
#     s3_stream.close()  # safe to close copy

#     # 🔹 Reset pointer for download
#     output.seek(0)

#     return send_file(
#         output,
#         mimetype='text/csv',
#         as_attachment=True,
#         download_name=filename
#     )




# if __name__ == "__main__":
#     app.run(debug=True)



import boto3
import os
from io import BytesIO

from flask import Flask, render_template, request, send_file
from dotenv import load_dotenv
import google.generativeai as genai
from werkzeug.utils import secure_filename
from PIL import Image
import json, re
import csv
import mysql.connector
from mysql.connector import Error
import pandas as pd
from io import StringIO
from datetime import datetime


# Load environment variables
load_dotenv()

def get_db_connection():
    """
    Creates and returns a connection to the MySQL database
    """
    try:
        host = os.getenv('MYSQL_HOST')
        user = os.getenv('MYSQL_USER')
        password = os.getenv('MYSQL_PASSWORD')
        database = os.getenv('MYSQL_DATABASE')
        
        # Debug: Check if environment variables are set
        if not all([host, user, password, database]):
            missing = [k for k, v in {'MYSQL_HOST': host, 'MYSQL_USER': user, 
                                     'MYSQL_PASSWORD': password, 'MYSQL_DATABASE': database}.items() if not v]
            print(f"❌ Missing environment variables: {', '.join(missing)}")
            print("💡 Make sure your .env file contains:")
            print("   MYSQL_HOST=bank-statement-db.c5a0q0mqetom.ap-south-1.rds.amazonaws.com")
            print("   MYSQL_USER=admin")
            print("   MYSQL_PASSWORD=Admin123")
            print("   MYSQL_DATABASE=bank_statement")
            return None
        
        connection = mysql.connector.connect(
            host=host,
            user=user,
            password=password,
            database=database
        )
        print(f"✅ Connected to MySQL database: {database} on {host}")
        return connection
    except Error as e:
        print(f"❌ Error connecting to MySQL Database: {e}")
        print(f"   Host: {os.getenv('MYSQL_HOST', 'NOT SET')}")
        print(f"   User: {os.getenv('MYSQL_USER', 'NOT SET')}")
        print(f"   Database: {os.getenv('MYSQL_DATABASE', 'NOT SET')}")
        return None
    except Exception as e:
        print(f"❌ Unexpected error connecting to database: {e}")
        return None


# Configure AWS S3 client
s3 = boto3.client(
    's3',
    aws_access_key_id=os.getenv("AWS_ACCESS_KEY_ID"),
    aws_secret_access_key=os.getenv("AWS_SECRET_ACCESS_KEY"),
    region_name='ap-south-1'  # Your AWS region (Asia Pacific - Mumbai)
)


# Configure Gemini API
genai.configure(api_key=os.getenv("GEMINI_API_KEY"))

# Flask app setup
app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = 'uploads'
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

# Store last extracted data in session-like variable (for demo purposes)
last_extracted_data = None


def extract_fields_from_image(image_path):
    """
    Sends image to Gemini API and returns extracted key-value pairs.
    """
    
    # try:
    model = genai.GenerativeModel("gemini-2.5-flash")
    # except Exception:
    #     try:
    #         model = genai.GenerativeModel("gemini-1.5-flash")
    #     except Exception:
    #         model = genai.GenerativeModel("gemini-pro-vision")

    prompt = """
Extract only the transaction table and key details from this bank statement image.

Return the result as a JSON object with the following structure:
{
  "account_holder_name": "",
  "account_number": "",
  "statement_period": "",
  "transactions": [
    {
      "date": "",
      "description": "",
      "payment": "",
      "amount": "",
      "balance": ""
    }
  ]
}
handle cases where payment is written instead of debit and amount for credits
Include only transaction rows and fill missing fields as empty strings.
"""

    # Open image directly instead of uploading
    img = Image.open(image_path)
    response = model.generate_content([prompt, img])

    try:
        text = response.text.strip()
        json_text = re.search(r'\{.*\}', text, re.DOTALL)
        if json_text:
            data = json.loads(json_text.group())
        else:
            data = {"Error": "No structured data found."}
    except Exception as e:
        data = {"Error": str(e), "raw_response": text if 'text' in locals() else "No response"}

    return data


@app.route("/", methods=["GET", "POST"])
def index():
    global last_extracted_data
    extracted_data = None
    db_status = None

    if request.method == "POST":
        file = request.files.get("image")
        if file:
            filename = secure_filename(file.filename)
            filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
            file.save(filepath)

            # Upload original image to S3
            try:
                with open(filepath, 'rb') as img_file:
                    s3_filename = f"statements/{datetime.now().strftime('%Y%m%d_%H%M%S')}_{filename}"
                    upload_to_s3(img_file, "cc-project-csv-store", s3_filename)
                    print(f"✅ Uploaded image to S3: {s3_filename}")
            except Exception as e:
                print(f"⚠️ Warning: Could not upload image to S3: {e}")

            # Extract data from image
            extracted_data = extract_fields_from_image(filepath)
            last_extracted_data = extracted_data  # Store for CSV download
            
            # Save to RDS immediately after extraction
            if extracted_data and 'Error' not in extracted_data:
                success, message, account_id = save_to_rds(extracted_data)
                db_status = {
                    'success': success,
                    'message': message,
                    'account_id': account_id
                }
                if success:
                    print(f"✅ {message}")
                else:
                    print(f"❌ {message}")

    return render_template("index.html", data=extracted_data, db_status=db_status)

def upload_to_s3(file_obj, bucket_name, object_name):
    """
    Uploads a file-like object (BytesIO) to AWS S3.
    """
    try:
        s3.upload_fileobj(file_obj, bucket_name, object_name)
        print(f"✅ Uploaded successfully to S3: s3://{bucket_name}/{object_name}")
        return True
    except Exception as e:
        print(f"❌ Error uploading to S3: {e}")
        return False


def save_to_rds(extracted_data):
    """
    Saves extracted bank statement data to RDS MySQL database.
    Returns (success: bool, message: str, account_id: int or None)
    """
    if not extracted_data or 'Error' in extracted_data:
        return False, "No valid data to save", None
    
    try:
        conn = get_db_connection()
        if not conn:
            return False, "Failed to connect to database", None
        
        cursor = conn.cursor()
        
        # Check if account already exists
        account_number = extracted_data.get('account_number', '')
        if account_number:
            cursor.execute("SELECT id FROM account_info WHERE account_number = %s", (account_number,))
            existing = cursor.fetchone()
            
            if existing:
                account_id = existing[0]
                print(f"ℹ️ Account {account_number} already exists (ID: {account_id}), adding new transactions.")
            else:
                # Insert account info
                cursor.execute("""
                    INSERT INTO account_info (account_holder, account_number, statement_period)
                    VALUES (%s, %s, %s)
                """, (
                    extracted_data.get('account_holder_name', ''),
                    account_number,
                    extracted_data.get('statement_period', '')
                ))
                account_id = cursor.lastrowid
                print(f"✅ Created new account record (ID: {account_id})")
        else:
            # If no account number, create a placeholder account or skip account creation
            # For now, we'll create a record with empty account number
            cursor.execute("""
                INSERT INTO account_info (account_holder, account_number, statement_period)
                VALUES (%s, %s, %s)
            """, (
                extracted_data.get('account_holder_name', 'Unknown'),
                '',
                extracted_data.get('statement_period', '')
            ))
            account_id = cursor.lastrowid
            print(f"✅ Created account record without account number (ID: {account_id})")
        
        # Insert transactions
        transactions = extracted_data.get('transactions', [])
        inserted_count = 0
        
        for txn in transactions:
            try:
                cursor.execute("""
                    INSERT INTO transactions 
                    (account_id, transaction_date, description, payment, amount, balance)
                    VALUES (%s, %s, %s, %s, %s, %s)
                """, (
                    account_id,
                    txn.get('date', ''),
                    txn.get('description', ''),
                    txn.get('payment', ''),
                    txn.get('amount', ''),
                    txn.get('balance', '')
                ))
                inserted_count += 1
            except Error as txn_error:
                print(f"⚠️ Error inserting transaction: {txn_error}")
                # Continue with next transaction
                continue
        
        conn.commit()
        print(f"✅ Successfully stored {inserted_count}/{len(transactions)} transactions in MySQL (RDS).")
        
        cursor.close()
        conn.close()
        
        return True, f"Saved {inserted_count} transactions to database", account_id
        
    except Error as e:
        error_msg = f"Database error: {e}"
        print(f"❌ {error_msg}")
        try:
            if 'cursor' in locals():
                cursor.close()
            if 'conn' in locals():
                conn.close()
        except:
            pass
        return False, error_msg, None
    except Exception as e:
        error_msg = f"Unexpected error: {e}"
        print(f"❌ {error_msg}")
        try:
            if 'cursor' in locals():
                cursor.close()
            if 'conn' in locals():
                conn.close()
        except:
            pass
        return False, error_msg, None


@app.route("/download_csv")
def download_csv():
    global last_extracted_data
    
    if not last_extracted_data or 'Error' in last_extracted_data:
        return "No data available to download", 400

    # Data should already be saved to RDS when extracted, but try again if needed
    # This ensures data is saved even if the initial save failed
    success, message, account_id = save_to_rds(last_extracted_data)
    if not success:
        print(f"⚠️ Warning: Could not save to database before CSV download: {message}")
    else:
        print(f"✅ Data verified/saved to database: {message}")

    # Generate CSV
    csv_content = StringIO()
    writer = csv.writer(csv_content)
    writer.writerow(['Account Information'])
    writer.writerow(['Account Holder', last_extracted_data.get('account_holder_name', '')])
    writer.writerow(['Account Number', last_extracted_data.get('account_number', '')])
    writer.writerow(['Statement Period', last_extracted_data.get('statement_period', '')])
    writer.writerow([])
    writer.writerow(['Date', 'Description', 'Payment', 'Amount', 'Balance'])

    for txn in last_extracted_data.get('transactions', []):
        writer.writerow([
            txn.get('date', ''),
            txn.get('description', ''),
            txn.get('payment', ''),
            txn.get('amount', ''),
            txn.get('balance', '')
        ])

    csv_bytes = csv_content.getvalue().encode('utf-8')
    output = BytesIO(csv_bytes)
    filename = f"bank_statement_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"

    # Upload to S3
    s3_stream = BytesIO(csv_bytes)
    upload_to_s3(s3_stream, "cc-project-csv-store", filename)
    print(f"S3 File: https://cc-project-csv-store.s3.amazonaws.com/{filename}")
    s3_stream.close()

    output.seek(0)
    return send_file(output, mimetype='text/csv', as_attachment=True, download_name=filename)



if __name__ == "__main__":
    app.run(debug=True)