from app.database.db_connection import db
import logging
from datetime import datetime

logger = logging.getLogger(__name__)

class Claim:
    """Claim model for database operations"""
    
    @staticmethod
    def create(user_id, policy_number, claim_amount, claim_reason, claim_description, 
               claim_date, policy_type, policyholder_age, claim_frequency, years_as_customer):
        """Create new claim"""
        query = """
        INSERT INTO claims 
        (user_id, policy_number, claim_amount, claim_reason, claim_description, 
         claim_date, policy_type, policyholder_age, claim_frequency, years_as_customer, claim_status)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, 'pending')
        """
        params = (user_id, policy_number, claim_amount, claim_reason, claim_description,
                  claim_date, policy_type, policyholder_age, claim_frequency, years_as_customer)
        
        try:
            claim_id = db.execute_insert(query, params)
            logger.info(f"Claim {claim_id} created successfully")
            return claim_id
        except Exception as e:
            logger.error(f"Error creating claim: {str(e)}")
            raise
    
    @staticmethod
    def get_by_id(claim_id):
        """Get claim by ID"""
        query = "SELECT * FROM claims WHERE claim_id = %s"
        try:
            result = db.execute_single(query, (claim_id,))
            return result
        except Exception as e:
            logger.error(f"Error fetching claim {claim_id}: {str(e)}")
            raise
    
    @staticmethod
    def get_by_user(user_id, limit=10, offset=0):
        """Get all claims for user"""
        query = """
        SELECT * FROM claims 
        WHERE user_id = %s 
        ORDER BY submission_date DESC 
        LIMIT %s OFFSET %s
        """
        try:
            results = db.execute_query(query, (user_id, limit, offset))
            return results
        except Exception as e:
            logger.error(f"Error fetching claims for user {user_id}: {str(e)}")
            raise
    
    @staticmethod
    def get_all(status=None, limit=10, offset=0):
        """Get all claims, optionally filtered by status"""
        if status:
            query = """
            SELECT * FROM claims 
            WHERE claim_status = %s 
            ORDER BY submission_date DESC 
            LIMIT %s OFFSET %s
            """
            params = (status, limit, offset)
        else:
            query = """
            SELECT * FROM claims 
            ORDER BY submission_date DESC 
            LIMIT %s OFFSET %s
            """
            params = (limit, offset)
        
        try:
            results = db.execute_query(query, params)
            return results
        except Exception as e:
            logger.error(f"Error fetching all claims: {str(e)}")
            raise
    
    @staticmethod
    def update_status(claim_id, status):
        """Update claim status"""
        query = "UPDATE claims SET claim_status = %s, updated_at = NOW() WHERE claim_id = %s"
        try:
            db.execute_update(query, (status, claim_id))
            logger.info(f"Claim {claim_id} status updated to {status}")
            return True
        except Exception as e:
            logger.error(f"Error updating claim status: {str(e)}")
            raise
    
    @staticmethod
    def get_count_by_status():
        """Get count of claims by status"""
        query = """
        SELECT claim_status, COUNT(*) as count 
        FROM claims 
        GROUP BY claim_status
        """
        try:
            results = db.execute_query(query)
            return results
        except Exception as e:
            logger.error(f"Error getting claim counts: {str(e)}")
            raise
    
    @staticmethod
    def get_statistics():
        """Get claim statistics"""
        query = """
        SELECT 
            COUNT(*) as total_claims,
            SUM(CASE WHEN claim_status = 'approved' THEN 1 ELSE 0 END) as approved_count,
            SUM(CASE WHEN claim_status = 'rejected' THEN 1 ELSE 0 END) as rejected_count,
            SUM(CASE WHEN claim_status = 'pending' THEN 1 ELSE 0 END) as pending_count,
            SUM(CASE WHEN claim_status = 'under_review' THEN 1 ELSE 0 END) as review_count,
            AVG(claim_amount) as avg_amount,
            SUM(claim_amount) as total_amount,
            MIN(claim_amount) as min_amount,
            MAX(claim_amount) as max_amount
        FROM claims
        """
        try:
            result = db.execute_single(query)
            return result
        except Exception as e:
            logger.error(f"Error getting claim statistics: {str(e)}")
            raise
