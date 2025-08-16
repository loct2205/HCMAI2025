import React from 'react';
import { History } from 'lucide-react';

const QueryHistory = () => {
  return (
    <div className="space-y-6">
      <div className="card">
        <div className="card-header">
          <div className="flex items-center">
            <History className="h-6 w-6 text-primary-600 mr-2" />
            <h2 className="text-xl font-semibold text-gray-900">Query History</h2>
          </div>
          <p className="mt-1 text-sm text-gray-600">
            View and manage your AI query history
          </p>
        </div>
        
        <div className="card-body">
          <div className="text-center py-12">
            <History className="h-12 w-12 text-gray-400 mx-auto mb-4" />
            <p className="text-gray-500">Query History functionality will be implemented here</p>
          </div>
        </div>
      </div>
    </div>
  );
};

export default QueryHistory; 