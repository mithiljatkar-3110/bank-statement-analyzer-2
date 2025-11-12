# Required Environment Variables

Your `dashboard.py` needs these **4 environment variables** to connect to your MySQL database:

## Required Variables

```
MYSQL_HOST=bank-statement-db.c5a0q0mqetom.ap-south-1.rds.amazonaws.com
MYSQL_USER=admin
MYSQL_PASSWORD=Admin123
MYSQL_DATABASE=bank_statement
```

## How to Set Them

### For Streamlit Community Cloud:
1. Go to your app dashboard
2. Click "Settings" → "Secrets"
3. Add each variable in the format:
   ```
   MYSQL_HOST=your-host-here
   MYSQL_USER=your-user-here
   MYSQL_PASSWORD=your-password-here
   MYSQL_DATABASE=your-database-here
   ```

### For Render:
1. Go to your service dashboard
2. Click "Environment" tab
3. Add each variable with its value

### For Railway:
1. Go to your project
2. Click "Variables" tab
3. Add each variable with its value

### For Local Development:
Create a `.env` file in the project root:
```
MYSQL_HOST=bank-statement-db.c5a0q0mqetom.ap-south-1.rds.amazonaws.com
MYSQL_USER=admin
MYSQL_PASSWORD=Admin123
MYSQL_DATABASE=bank_statement
```

**⚠️ Important:** Never commit the `.env` file to GitHub!

