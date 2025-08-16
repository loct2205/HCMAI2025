import React from 'react';
import { Upload } from 'lucide-react';

const FileUpload = () => {
  return (
    <div className="space-y-6">
      <div className="card">
        <div className="card-header">
          <div className="flex items-center">
            <Upload className="h-6 w-6 text-primary-600 mr-2" />
            <h2 className="text-xl font-semibold text-gray-900">File Upload & Analysis</h2>
          </div>
          <p className="mt-1 text-sm text-gray-600">
            Upload files for AI analysis and processing
          </p>
        </div>
        
        <div className="card-body">
          <div className="text-center py-12">
            <Upload className="h-12 w-12 text-gray-400 mx-auto mb-4" />
            <p className="text-gray-500">File Upload functionality will be implemented here</p>
          </div>
        </div>
      </div>
    </div>
  );
};

export default FileUpload; 