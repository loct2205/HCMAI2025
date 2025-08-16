import React from 'react';
import { Settings as SettingsIcon } from 'lucide-react';

const Settings = () => {
  return (
    <div className="space-y-6">
      <div className="card">
        <div className="card-header">
          <div className="flex items-center">
            <SettingsIcon className="h-6 w-6 text-primary-600 mr-2" />
            <h2 className="text-xl font-semibold text-gray-900">Settings</h2>
          </div>
          <p className="mt-1 text-sm text-gray-600">
            Configure AI providers and system settings
          </p>
        </div>
        
        <div className="card-body">
          <div className="text-center py-12">
            <SettingsIcon className="h-12 w-12 text-gray-400 mx-auto mb-4" />
            <p className="text-gray-500">Settings functionality will be implemented here</p>
          </div>
        </div>
      </div>
    </div>
  );
};

export default Settings; 