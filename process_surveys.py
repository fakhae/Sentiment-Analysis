
import database  # Assuming this is your module for DB connections
import helper   # Your sentiment analysis module
import band_caterer_classifier  # Your classifier module
# Add this function at the top of process_surveys.py
def load_categories_from_db():
    """Load categories/subcategories from DB and update helper.categories"""
    conn = database.get_db_connection()
    cursor = conn.cursor()

    try:
        # Fetch categories and subcategories
        cursor.execute("SELECT [ID], [Name] FROM [category]")
        category_rows = cursor.fetchall()
        cursor.execute("SELECT [ID], [ParentID], [Name] FROM [subcategory]")
        subcategory_rows = cursor.fetchall()

        # Create consistent return structure
        category_id_map = {row[1].strip().lower(): row[0] for row in category_rows}
        subcategory_id_map = {
            (row[1], row[2].strip().lower()): row[0] 
            for row in subcategory_rows
        }
        categories = {
            row[1].strip().lower(): [
                sub[2].strip().lower() 
                for sub in subcategory_rows 
                if sub[1] == row[0]]
            for row in category_rows
        }

        # Always return 3 values (None for unused returns when called from API)
        return category_id_map, subcategory_id_map, categories
        
    except Exception as e:
        print(f"Error loading categories: {e}")
        return {}, {}, {}  # Return empty dicts on error
    finally:
        conn.close()

def get_next_tracking_id():
    """
    Get the next available TrackingID for BatchProgress by finding the maximum existing ID and incrementing it.
    """
    conn = database.get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("SELECT MAX([TrackingID]) FROM [BatchProgress]")
        max_id = cursor.fetchone()[0]
        if max_id is None:
            return 1  # Start at 1 if table is empty
        else:
            return int(max_id) + 1  # Convert string to integer and increment
    except Exception as e:
        print(f"Error getting next TrackingID: {str(e)}")
        raise
    finally:
        conn.close()
        
def process_pending_surveys(batch_size=100):
    """
    Process unprocessed surveys in batches, with full BatchProgress tracking.

    Args:
        batch_size (int): Number of surveys to process in each batch (default: 100).
    """
    conn = database.get_db_connection()
    cursor = conn.cursor()

    try:
        # Step 1: Create a new batch record with a manually generated TrackingID
        batch_id = get_next_tracking_id()
        cursor.execute(
            "INSERT INTO [BatchProgress] ([TrackingID], [TotalRecords], [ProcessedRecords], [Status]) "
            "VALUES (?, 0, 0, 'Starting')",
            (batch_id,)
        )
        if cursor.rowcount != 1:
            raise Exception("Failed to insert BatchProgress record")
        conn.commit()
        print(f"Created BatchProgress record ID: {batch_id}")

        # Step 2: Load categories and validate
        # Note: Assuming load_categories_from_db() is defined elsewhere and returns these values
        category_id_map, subcategory_id_map, loaded_categories = load_categories_from_db()
        if not category_id_map or not subcategory_id_map:
            raise Exception("Failed to load category mappings from database")
        helper.categories = loaded_categories

        # Step 3: Get total count of unprocessed surveys
        cursor.execute("SELECT COUNT(*) FROM [survey_mf] WHERE [Flag] = 0")
        total_records = cursor.fetchone()[0]

        # Update batch with total records
        cursor.execute(
            "UPDATE [BatchProgress] SET [TotalRecords] = ?, [Status] = 'Loading' "
            "WHERE [TrackingID] = ?",
            (total_records, batch_id)
        )
        conn.commit()

        # Check if there are no surveys to process
        if total_records == 0:
            print("No pending surveys to process")
            cursor.execute(
                "UPDATE [BatchProgress] SET [Status] = 'Completed', [LastUpdated] = GETDATE() "
                "WHERE [TrackingID] = ?",
                (batch_id,)
            )
            conn.commit()
            return

        # Step 4: Process surveys in batches
        processed_count = 0
        COMMENT_COLUMNS = [
            "[CommentOnLikelihoodToRecommend]",
            "[CommentOnLikelihoodToRecommend1]",
            "[CommentOnLikelihoodToRecommend2]"
        ]

        while True:
            # Fetch a batch of unprocessed surveys
            select_columns = [
                "[SurveyID]", "[DepartureAirport]",
                "[ArrivalAirport]", "[TypeOfFlight]"
            ] + COMMENT_COLUMNS

            cursor.execute(
                f"SELECT TOP ({batch_size}) {', '.join(select_columns)} "
                "FROM [survey_mf] WHERE [Flag] = 0"
            )
            surveys = cursor.fetchall()

            # Exit loop if no more surveys are found
            if not surveys:
                break

            # Process each survey in the batch
            for survey in surveys:
                survey_id, departure_airport, arrival_airport, flight_type, *comments = survey
                survey_comments = [c.strip() for c in comments if c and c.strip()]

                insertion_data = []
                for comment in survey_comments:
                    result = helper.detect_aspects_and_sentiment(comment)
                    for category, data in result.items():
                        category_lower = category.lower().strip()
                        subcategory_lower = data['subcategory'].lower().strip()

                        category_id = category_id_map.get(category_lower)
                        if category_id:
                            subcategory_id = subcategory_id_map.get((category_id, subcategory_lower))
                            if subcategory_id:
                                insertion_data.append((
                                    survey_id,
                                    category_id,
                                    subcategory_id,
                                    data['sentiment_score'],
                                    "AI"
                                ))

                # Insert sentiment analysis results if any
                if insertion_data:
                    cursor.executemany(
                        "EXEC InsertSurveyResults ?, ?, ?, ?, ?",
                        insertion_data
                    )

                # Process bands/caterers
                band_caterer_classifier.classify_band_and_caterer(
                    survey_id, departure_airport, arrival_airport, flight_type
                )

                # Mark survey as processed
                cursor.execute(
                    "UPDATE [survey_mf] SET [Flag] = 1 WHERE [SurveyID] = ?",
                    (survey_id,)
                )

                processed_count += 1

                # Update progress every 10 records
                if processed_count % 10 == 0:
                    cursor.execute(
                        "UPDATE [BatchProgress] SET [ProcessedRecords] = ?, "
                        "[Status] = 'Processing', [LastUpdated] = GETDATE() "
                        "WHERE [TrackingID] = ?",
                        (processed_count, batch_id)
                    )
                    conn.commit()

            # Commit changes after each batch
            conn.commit()

        # Step 5: Final batch update
        cursor.execute(
            "UPDATE [BatchProgress] SET [ProcessedRecords] = ?, "
            "[Status] = 'Completed', [LastUpdated] = GETDATE() "
            "WHERE [TrackingID] = ?",
            (processed_count, batch_id)
        )
        conn.commit()

        print(f"Successfully processed {processed_count} surveys. Batch ID: {batch_id}")

    except Exception as e:
        # Update batch status to 'Failed' if an error occurs
        cursor.execute(
            "UPDATE [BatchProgress] SET [Status] = 'Failed', "
            "[LastUpdated] = GETDATE() WHERE [TrackingID] = ?",
            (batch_id,)
        )
        conn.commit()
        raise Exception(f"Batch processing failed: {str(e)}")

    finally:
        # Ensure the database connection is always closed
        conn.close()