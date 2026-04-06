from database import db_manager
from models import FinancialRecord, TransactionType
from datetime import datetime, timedelta

class FinancialService:
    def create_record(self, amount, type, category, notes, user_id):
        record = FinancialRecord(amount=amount, type=type, category=category, notes=notes, user_id=user_id)
        
        db_manager.get_mongo_collection('financial_records').insert_one({
            'id': record.id,
            'amount': record.amount,
            'type': record.type,
            'category': record.category,
            'date': record.date,
            'notes': record.notes,
            'user_id': record.user_id,
            'created_at': record.created_at
        })
        return record
    
    def get_records(self, user_id, filters=None):
        query = {'user_id': user_id} if user_id else {}
        
        if filters:
            if filters.get('type'):
                query['type'] = filters['type']
            if filters.get('category'):
                query['category'] = {'$regex': filters['category'], '$options': 'i'}
            if filters.get('start_date'):
                query['date'] = {'$gte': datetime.fromisoformat(filters['start_date'])}
        
        records = []
        for doc in db_manager.get_mongo_collection('financial_records').find(query).sort('date', -1).limit(100):
            records.append(FinancialRecord(**doc))
        return records
    
    def update_record(self, record_id, user_id, **updates):
        update_data = {'$set': updates}
        result = db_manager.get_mongo_collection('financial_records').update_one(
            {'id': record_id, 'user_id': user_id},
            update_data
        )
        return result.modified_count > 0
    
    def delete_record(self, record_id, user_id):
        result = db_manager.get_mongo_collection('financial_records').delete_one(
            {'id': record_id, 'user_id': user_id}
        )
        return result.deleted_count > 0