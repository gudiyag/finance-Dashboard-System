from database import db_manager
from datetime import datetime, timedelta
from services.financial_service import FinancialService

class DashboardService:
    def get_summary(self, user_id):
        pipeline = [
            {'$match': {'user_id': user_id}},
            {
                '$group': {
                    '_id': '$type',
                    'total': {'$sum': '$amount'}
                }
            }
        ]
        
        type_totals = dict((doc['_id'], doc['total']) for doc in 
                          db_manager.get_mongo_collection('financial_records').aggregate(pipeline))
        
        total_income = type_totals.get('income', 0)
        total_expenses = type_totals.get('expense', 0)
        net_balance = total_income - total_expenses
        
        # Category wise totals
        category_pipeline = [
            {'$match': {'user_id': user_id}},
            {
                '$group': {
                    '_id': '$category',
                    'total': {'$sum': '$amount'}
                }
            },
            {'$sort': {'total': -1}},
            {'$limit': 5}
        ]
        categories = list(db_manager.get_mongo_collection('financial_records').aggregate(category_pipeline))
        
        # Recent activity (last 10 records)
        recent = list(db_manager.get_mongo_collection('financial_records')
                     .find({'user_id': user_id})
                     .sort('created_at', -1)
                     .limit(10))
        
        return {
            'total_income': round(total_income, 2),
            'total_expenses': round(total_expenses, 2),
            'net_balance': round(net_balance, 2),
            'category_totals': categories,
            'recent_activity': recent
        }