import React, { useState, useEffect } from 'react';
import { useQuery } from 'react-query';
import { 
  Activity, 
  Database, 
  Zap, 
  Users, 
  Clock, 
  TrendingUp,
  CheckCircle,
  AlertCircle,
  XCircle,
  Brain
} from 'lucide-react';
import { format } from 'date-fns';

const Dashboard = () => {
  const [realTimeData, setRealTimeData] = useState({
    activeQueries: 0,
    systemLoad: 65,
    lastUpdate: new Date()
  });

  // Fetch system health
  const { data: healthData } = useQuery('health', 
    () => fetch('/api/health').then(res => res.json()),
    { refetchInterval: 5000 }
  );

  // Fetch query statistics  
  const { data: statsData } = useQuery('stats',
    () => fetch('/api/history/stats').then(res => res.json()),
    { refetchInterval: 10000 }
  );

  // Fetch recent logs
  const { data: logsData } = useQuery('recentLogs',
    () => fetch('/api/logs/live?last_minutes=30').then(res => res.json()),
    { refetchInterval: 5000 }
  );

  // Simulate real-time updates
  useEffect(() => {
    const interval = setInterval(() => {
      setRealTimeData(prev => ({
        activeQueries: Math.floor(Math.random() * 10),
        systemLoad: Math.floor(Math.random() * 100),
        lastUpdate: new Date()
      }));
    }, 3000);

    return () => clearInterval(interval);
  }, []);

  const quickStats = [
    {
      title: 'Total Queries',
      value: statsData?.total_queries || 0,
      icon: Database,
      color: 'text-primary-600',
      bgColor: 'bg-primary-50'
    },
    {
      title: 'Queries Today',
      value: statsData?.recent_queries_24h || 0,
      icon: TrendingUp,
      color: 'text-success-600',
      bgColor: 'bg-success-50'
    },
    {
      title: 'Active Queries',
      value: realTimeData.activeQueries,
      icon: Activity,
      color: 'text-warning-600',
      bgColor: 'bg-warning-50'
    },
    {
      title: 'System Load',
      value: `${realTimeData.systemLoad}%`,
      icon: Zap,
      color: 'text-error-600',
      bgColor: 'bg-error-50'
    }
  ];

  const aiProviderStatus = [
    {
      name: 'Gemini',
      status: healthData?.ai_agents?.gemini ? 'online' : 'offline',
      model: 'gemini-pro-vision'
    },
    {
      name: 'OpenAI',
      status: healthData?.ai_agents?.openai ? 'online' : 'offline',
      model: 'gpt-4-vision'
    },
    {
      name: 'Claude',
      status: healthData?.ai_agents?.claude ? 'online' : 'offline',
      model: 'claude-3-opus'
    }
  ];

  const getStatusIcon = (status) => {
    switch (status) {
      case 'online':
        return <CheckCircle className="h-5 w-5 text-success-500" />;
      case 'warning':
        return <AlertCircle className="h-5 w-5 text-warning-500" />;
      case 'offline':
        return <XCircle className="h-5 w-5 text-error-500" />;
      default:
        return <Activity className="h-5 w-5 text-gray-500" />;
    }
  };

  const getLogLevelColor = (level) => {
    switch (level) {
      case 'ERROR':
        return 'text-error-600 bg-error-50';
      case 'WARNING':
        return 'text-warning-600 bg-warning-50';
      case 'INFO':
        return 'text-primary-600 bg-primary-50';
      default:
        return 'text-gray-600 bg-gray-50';
    }
  };

  return (
    <div className="space-y-6">
      {/* Welcome Section */}
      <div className="bg-gradient-to-r from-primary-600 to-primary-800 rounded-lg shadow-lg p-6 text-white">
        <div className="flex items-center">
          <Brain className="h-12 w-12 text-white" />
          <div className="ml-4">
            <h1 className="text-2xl font-bold">AI Challenge 2025</h1>
            <p className="text-primary-100">Multimedia Query Assistant Dashboard</p>
          </div>
        </div>
        <div className="mt-4 text-sm text-primary-100">
          Last updated: {format(realTimeData.lastUpdate, 'HH:mm:ss')}
        </div>
      </div>

      {/* Quick Stats */}
      <div className="grid grid-cols-1 gap-5 sm:grid-cols-2 lg:grid-cols-4">
        {quickStats.map((stat, index) => {
          const Icon = stat.icon;
          return (
            <div key={index} className="card">
              <div className="card-body">
                <div className="flex items-center">
                  <div className={`flex-shrink-0 ${stat.bgColor} rounded-md p-3`}>
                    <Icon className={`h-6 w-6 ${stat.color}`} />
                  </div>
                  <div className="ml-5 w-0 flex-1">
                    <dl>
                      <dt className="text-sm font-medium text-gray-500 truncate">
                        {stat.title}
                      </dt>
                      <dd className="text-lg font-medium text-gray-900">
                        {stat.value}
                      </dd>
                    </dl>
                  </div>
                </div>
              </div>
            </div>
          );
        })}
      </div>

      <div className="grid grid-cols-1 gap-6 lg:grid-cols-2">
        {/* AI Providers Status */}
        <div className="card">
          <div className="card-header">
            <h3 className="text-lg font-medium text-gray-900">AI Providers Status</h3>
          </div>
          <div className="card-body">
            <div className="space-y-4">
              {aiProviderStatus.map((provider, index) => (
                <div key={index} className="flex items-center justify-between">
                  <div className="flex items-center">
                    {getStatusIcon(provider.status)}
                    <div className="ml-3">
                      <p className="text-sm font-medium text-gray-900">{provider.name}</p>
                      <p className="text-sm text-gray-500">{provider.model}</p>
                    </div>
                  </div>
                  <span className={`badge ${
                    provider.status === 'online' ? 'badge-success' : 'badge-error'
                  }`}>
                    {provider.status}
                  </span>
                </div>
              ))}
            </div>
          </div>
        </div>

        {/* Query Types Distribution */}
        <div className="card">
          <div className="card-header">
            <h3 className="text-lg font-medium text-gray-900">Query Types</h3>
          </div>
          <div className="card-body">
            <div className="space-y-4">
              {statsData?.type_distribution && Object.entries(statsData.type_distribution).map(([type, count]) => (
                <div key={type} className="flex items-center justify-between">
                  <span className="text-sm font-medium text-gray-900 capitalize">
                    {type.replace('_', ' ')}
                  </span>
                  <div className="flex items-center">
                    <div className="w-20 bg-gray-200 rounded-full h-2 mr-3">
                      <div 
                        className="bg-primary-600 h-2 rounded-full" 
                        style={{
                          width: `${(count / Math.max(...Object.values(statsData.type_distribution))) * 100}%`
                        }}
                      ></div>
                    </div>
                    <span className="text-sm text-gray-500">{count}</span>
                  </div>
                </div>
              ))}
            </div>
          </div>
        </div>

        {/* Recent System Logs */}
        <div className="card lg:col-span-2">
          <div className="card-header">
            <div className="flex items-center justify-between">
              <h3 className="text-lg font-medium text-gray-900">Recent System Activity</h3>
              <span className="text-sm text-gray-500">
                Last 30 minutes ({logsData?.total_logs || 0} events)
              </span>
            </div>
          </div>
          <div className="card-body p-0">
            <div className="max-h-64 overflow-y-auto">
              {logsData?.logs?.slice(0, 10).map((log, index) => (
                <div key={index} className={`px-6 py-3 border-b border-gray-100 ${getLogLevelColor(log.level)}`}>
                  <div className="flex items-center justify-between">
                    <div className="flex items-center">
                      <span className="text-xs font-medium">
                        [{log.level}]
                      </span>
                      <span className="ml-2 text-sm">
                        {log.component && `[${log.component}]`} {log.message}
                      </span>
                    </div>
                    <span className="text-xs text-gray-400">
                      {Math.floor(log.time_ago_seconds)}s ago
                    </span>
                  </div>
                </div>
              ))}
            </div>
          </div>
        </div>
      </div>

      {/* System Performance */}
      <div className="card">
        <div className="card-header">
          <h3 className="text-lg font-medium text-gray-900">System Performance</h3>
        </div>
        <div className="card-body">
          <div className="grid grid-cols-1 gap-6 sm:grid-cols-3">
            <div>
              <div className="flex items-center justify-between mb-2">
                <span className="text-sm font-medium text-gray-900">CPU Usage</span>
                <span className="text-sm text-gray-500">{realTimeData.systemLoad}%</span>
              </div>
              <div className="progress-bar">
                <div 
                  className="progress-fill" 
                  style={{ width: `${realTimeData.systemLoad}%` }}
                ></div>
              </div>
            </div>
            
            <div>
              <div className="flex items-center justify-between mb-2">
                <span className="text-sm font-medium text-gray-900">Memory Usage</span>
                <span className="text-sm text-gray-500">45%</span>
              </div>
              <div className="progress-bar">
                <div className="progress-fill" style={{ width: '45%' }}></div>
              </div>
            </div>
            
            <div>
              <div className="flex items-center justify-between mb-2">
                <span className="text-sm font-medium text-gray-900">Disk Usage</span>
                <span className="text-sm text-gray-500">23%</span>
              </div>
              <div className="progress-bar">
                <div className="progress-fill" style={{ width: '23%' }}></div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};

export default Dashboard; 