import pyodbc
from collections import defaultdict
# ✅ Database Connection Configuration
DB_SERVER = "DESKTOP-34SG4DT"
DB_NAME = "PayPeople"
DB_USER = "sa"
DB_PASSWORD = "123456789101112"

CATEGORY_TABLE = "category"
SUBCATEGORY_TABLE = "subcategory"
SURVEY_RESULTS_TABLE = "survey_dt"

# ✅ Function to Connect to SQL Server
def get_db_connection():
    conn = pyodbc.connect(
        f"DRIVER={{ODBC Driver 17 for SQL Server}};"
        f"SERVER={DB_SERVER};"
        f"DATABASE={DB_NAME};"
        f"UID={DB_USER};"
        f"PWD={DB_PASSWORD}"
    )
    return conn
# Add this new function to database.py
# Add this new function to database.py
def load_categories():
    """Centralized category loader used by both process_surveys and model_api"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    try:
        # Get categories and subcategories
        cursor.execute("SELECT [ID], [Name] FROM [category]")
        categories = {row[1].strip().lower(): row[0] for row in cursor.fetchall()}
        
        cursor.execute("SELECT [ParentID], [Name] FROM [subcategory]")
        subcategories = defaultdict(list)
        for parent_id, name in cursor.fetchall():
            subcategories[parent_id].append(name.strip().lower())
            
        return categories, subcategories
        
    finally:
        conn.close()

# ✅ Fetch `Category ID` by `Category Name`
def get_category_id(category_name):
    """
    Fetches the Category ID based on the Category Name.
    Returns:
    - Category ID if found
    - None if no match is found
    """
    try:
        conn = get_db_connection()
        cursor = conn.cursor()

        query = f"SELECT ID FROM {CATEGORY_TABLE} WHERE Name = ?"
        cursor.execute(query, (category_name,))
        result = cursor.fetchone()

        cursor.close()
        conn.close()
        
        return result[0] if result else None  # ✅ Returns Category ID if found

    except Exception as e:
        print(f"❌ Error Fetching Category ID: {e}")
        return None

# ✅ Fetch `SubCategory ID` by `Category ID` & `SubCategory Name`
def get_subcategory_id(category_id, subcategory_name):
    """
    Fetches the Subcategory ID using Category ID and Subcategory Name.
    Returns:
    - Subcategory ID if found
    - None if no match is found
    """
    try:
        conn = get_db_connection()
        cursor = conn.cursor()

        query = f"SELECT ID FROM {SUBCATEGORY_TABLE} WHERE ParentID = ? AND Name = ?"
        cursor.execute(query, (category_id, subcategory_name))
        result = cursor.fetchone()

        cursor.close()
        conn.close()
        
        return result[0] if result else None  # ✅ Returns Subcategory ID if found

    except Exception as e:
        print(f"❌ Error Fetching SubCategory ID: {e}")
        return None

# In database.py

def update_or_insert_survey_mf(survey_id, bands, caterers):
    """
    Updates or inserts a record in the survey_mf table based on SurveyID.
    
    Parameters:
        - survey_id: The unique survey identifier.
        - bands: The band value (integer or None).
        - caterers: The caterer name (string).
    """
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        
        # Check if the SurveyID exists in survey_mf
        cursor.execute("SELECT COUNT(*) FROM survey_mf WHERE SurveyID = ?", (survey_id,))
        exists = cursor.fetchone()[0] > 0
        
        if exists:
            # Update existing row
            cursor.execute("""
                UPDATE survey_mf
                SET Bands = ?, Caterers = ?
                WHERE SurveyID = ?
            """, (bands, caterers, survey_id))
            print(f"✅ Updated Bands & Caterers for Survey {survey_id}")
        else:
            # Insert new row
            cursor.execute("""
                INSERT INTO survey_mf (SurveyID, Bands, Caterers)
                VALUES (?, ?, ?)
            """, (survey_id, bands, caterers))
            print(f"✅ Inserted Bands & Caterers for Survey {survey_id}")
        
        conn.commit()
        cursor.close()
        conn.close()
        
    except Exception as e:
        print(f"❌ Error Updating/Inserting Survey MF: {e}")
def insert_survey_results_bulk(data_list):
    """
    Inserts or updates multiple rows into survey_dt in a single transaction.
    Updates existing records if SurveyID, CategoryID, and SubCategoryID match.
    
    Parameters:
        - `data_list`: List of tuples (survey_id, category_id, subcategory_id, score, Type)
    """
    if not data_list:
        print("⚠️ No data to insert.")
        return

    try:
        conn = get_db_connection()
        cursor = conn.cursor()

        # Process each row in the batch
        inserted_count = 0
        updated_count = 0

        for survey_id, category_id, subcategory_id, score, type_ in data_list:
            # Check if a record with the same SurveyID, CategoryID, and SubCategoryID exists
            check_query = f"""
            SELECT COUNT(*) FROM {SURVEY_RESULTS_TABLE}
            WHERE SurveyID = ? AND CategoryID = ? AND SubCategoryID = ?
            """
            cursor.execute(check_query, (survey_id, category_id, subcategory_id))
            exists = cursor.fetchone()[0] > 0

            if exists:
                # Update existing record
                update_query = f"""
                UPDATE {SURVEY_RESULTS_TABLE}
                SET Score = ?, Type = ?
                WHERE SurveyID = ? AND CategoryID = ? AND SubCategoryID = ?
                """
                cursor.execute(update_query, (score, type_, survey_id, category_id, subcategory_id))
                updated_count += 1
            else:
                # Insert new record
                insert_query = f"""
                INSERT INTO {SURVEY_RESULTS_TABLE} (SurveyID, CategoryID, SubCategoryID, Score, Type)
                VALUES (?, ?, ?, ?, ?)
                """
                cursor.execute(insert_query, (survey_id, category_id, subcategory_id, score, type_))
                inserted_count += 1

        # Commit the transaction
        conn.commit()
        cursor.close()
        conn.close()
        print(f"✅ {inserted_count} Records Inserted, {updated_count} Records Updated Successfully.")

    except Exception as e:
        print(f"❌ Error Inserting/Updating Data: {e}")
        if 'conn' in locals():
            conn.rollback()  # Roll back on error
            cursor.close()
            conn.close()

