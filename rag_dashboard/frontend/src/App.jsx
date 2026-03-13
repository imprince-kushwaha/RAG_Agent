import React, { useState, useEffect } from 'react';
import {
  BarChart, Bar, LineChart, Line, PieChart, Pie, Cell,
  ResponsiveContainer, XAxis, YAxis, CartesianGrid, Tooltip, Legend,
  AreaChart, Area
} from 'recharts';
import {
  LayoutDashboard,
  MessageSquare,
  FileText,
  Clock,
  Target,
  TrendingUp,
  TrendingDown,
  RefreshCw,
  Send,
  ChevronRight,
  ChevronDown,
  Search,
  Filter,
  Download,
  MoreVertical,
  AlertCircle,
  CheckCircle,
  Globe,
  Users,
  BookOpen,
  Zap,
  PieChart as PieChartIcon,
  BarChart3,
  LineChart as LineChartIcon,
  Activity,
  Star,
  ThumbsUp,
  ThumbsDown,
  HelpCircle,
  Settings,
  Bell,
  User,
  LogOut,
  Sun,
  Moon,
  Menu,
  CircleX
} from 'lucide-react';

function App() {
  const [analytics, setAnalytics] = useState(null);
  const [query, setQuery] = useState('');
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [kValue, setKValue] = useState(5);
  const [timeRange, setTimeRange] = useState('week');
  const [selectedMetric, setSelectedMetric] = useState('queries');
  const [darkMode, setDarkMode] = useState(true);
  const [sidebarOpen, setSidebarOpen] = useState(true);

  // states for redis
  const [history, setHistory] = useState([]);
  const [showHistory, setShowHistory] = useState(false);
  const [filteredHistory, setFilteredHistory] = useState([]);

  // Fetch analytics on load
  useEffect(() => {
    fetchAnalytics();
    fetchHistory();
  }, []);

  const fetchAnalytics = async () => {
    try {
      const res = await fetch('http://localhost:8000/api/analytics');
      const data = await res.json();
      setAnalytics(data);
    } catch (error) {
      console.error('Failed to fetch analytics:', error);
    }
  };

  const fetchHistory = async () => {
    try {
      const res = await fetch('http://localhost:8000/api/history');
      const data = await res.json();
      setHistory(data.history || []);
    } catch (error) {
      console.error('Failed to fetch history:', error);
    }
  };
  const handleQuery = async () => {
    if (!query.trim()) return;

    setLoading(true);
    try {
      const res = await fetch('http://localhost:8000/api/query', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ query, k: kValue })
      });
      const data = await res.json();
      setResult(data);
      // Refresh history after new query
      await fetchAnalytics();
      await fetchHistory();
    } catch (error) {
      console.error('Query failed:', error);
    } finally {
      setLoading(false);
    }
  };

  // Colors for charts - professional palette
  const COLORS = ['#3B82F6', '#10B981', '#F59E0B', '#EF4444', '#8B5CF6', '#EC4899'];

  // Dark mode colors
  const theme = {
    background: darkMode ? 'bg-gray-900' : 'bg-gray-50',
    card: darkMode ? 'bg-gray-800' : 'bg-white',
    text: darkMode ? 'text-white' : 'text-gray-900',
    textSecondary: darkMode ? 'text-gray-400' : 'text-gray-600',
    border: darkMode ? 'border-gray-700' : 'border-gray-200',
    hover: darkMode ? 'hover:bg-gray-700' : 'hover:bg-gray-50',
    chartGrid: darkMode ? '#374151' : '#E5E7EB',
    chartText: darkMode ? '#9CA3AF' : '#6B7280'
  };

  return (
    <div className={`min-h-screen ${theme.background} transition-colors duration-300`}>
      {/* Sidebar */}
      <div className={`fixed left-0 top-0 h-full ${theme.card} ${theme.border} border-r shadow-xl transition-all duration-300 ${sidebarOpen ? 'w-64' : 'w-20'} z-20`}>
        <div className="p-4">
          <div className="flex items-center justify-between mb-8">
            {sidebarOpen ? (
              <div className="flex items-center space-x-2">
                <div className="p-2 bg-blue-600 rounded-lg">
                  <LayoutDashboard className="w-5 h-5 text-white" />
                </div>
                <span className={`font-bold text-xl ${theme.text}`}>RAG Dash</span>
              </div>
            ) : (
              <div className="p-2 bg-blue-600 rounded-lg mx-auto">
                <LayoutDashboard className="w-5 h-5 text-white" />
              </div>
            )}
            <button
              onClick={() => setSidebarOpen(!sidebarOpen)}
              className={`p-1 rounded-lg ${theme.hover}`}
            >
              <ChevronRight className={`w-5 h-5 ${theme.text} transform transition-transform ${!sidebarOpen && 'rotate-180'}`} />
            </button>
          </div>

          <nav className="space-y-2">
            {[
              { icon: LayoutDashboard, label: 'Dashboard', active: true },
              { icon: MessageSquare, label: 'Analytics' },
              { icon: FileText, label: 'Documents' },
              { icon: Users, label: 'Users' },
              { icon: Settings, label: 'Settings' }
            ].map((item, index) => (
              <button
                key={index}
                className={`w-full flex items-center ${sidebarOpen ? 'px-4' : 'px-2 justify-center'} py-3 rounded-lg transition-all ${item.active
                  ? 'bg-blue-600 text-white'
                  : `${theme.textSecondary} ${theme.hover}`
                  }`}
              >
                <item.icon className={`w-5 h-5 ${sidebarOpen ? 'mr-3' : ''}`} />
                {sidebarOpen && <span>{item.label}</span>}
              </button>
            ))}
          </nav>
        </div>

        {/* User Profile */}
        <div className={`absolute bottom-0 left-0 right-0 p-4 ${theme.border} border-t`}>
          <div className={`flex items-center ${sidebarOpen ? 'space-x-3' : 'justify-center'}`}>
            <div className="w-10 h-10 rounded-full bg-gradient-to-r from-blue-500 to-blue-600 flex items-center justify-center">
              <User className="w-5 h-5 text-white" />
            </div>
            {sidebarOpen && (
              <>
                <div className="flex-1">
                  <p className={`text-sm font-medium ${theme.text}`}>John Doe</p>
                  <p className={`text-xs ${theme.textSecondary}`}>Admin</p>
                </div>
                <button className={`p-1 rounded-lg ${theme.hover}`}>
                  <LogOut className={`w-4 h-4 ${theme.textSecondary}`} />
                </button>
              </>
            )}
          </div>
        </div>
      </div>

      {/* Main Content */}
      <div className={`transition-all duration-300 ${sidebarOpen ? 'ml-64' : 'ml-20'}`}>
        {/* Top Navigation */}
        <div className={`sticky top-0 z-10 ${theme.card} ${theme.border} border-b shadow-lg`}>
          <div className="px-6 py-4">
            <div className="flex items-center justify-between">
              <div className="flex items-center space-x-4">
                <h1 className={`text-2xl font-bold ${theme.text}`}>Analytics Dashboard</h1>
              </div>

              <div className="flex items-center space-x-3">
                {/* Search */}
                <div className={`relative ${darkMode ? 'bg-gray-700' : 'bg-gray-100'} rounded-lg`}>
                  <Search className={`absolute left-3 top-1/2 transform -translate-y-1/2 w-4 h-4 ${theme.textSecondary}`} />
                  <input
                    type="text"
                    placeholder="Search..."
                    className={`pl-10 pr-4 py-2 ${darkMode ? 'bg-gray-700' : 'bg-gray-100'} rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500 ${theme.text}`}
                  />
                </div>

                {/* Actions */}
                <button className={`p-2 rounded-lg ${theme.hover}`}>
                  <Bell className={`w-5 h-5 ${theme.textSecondary}`} />
                </button>
                <button
                  onClick={() => setDarkMode(!darkMode)}
                  className={`p-2 rounded-lg ${theme.hover}`}
                >
                  {darkMode ?
                    <Sun className={`w-5 h-5 ${theme.textSecondary}`} /> :
                    <Moon className={`w-5 h-5 ${theme.textSecondary}`} />
                  }
                </button>
                <button className={`p-2 rounded-lg ${theme.hover}`}>
                  <RefreshCw className={`w-5 h-5 ${theme.textSecondary}`} />
                </button>
              </div>
            </div>
          </div>
        </div>

        <div className="p-6">
          {/* KPI Cards with enhanced design */}
          {analytics && (
            <>
              <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 mb-8">
                {[
                  {
                    label: 'Total Queries',
                    value: analytics.total_queries,
                    icon: MessageSquare,
                    trend: '+12.5%',
                    trendUp: true,
                    color: 'from-blue-600 to-blue-700',
                    bgColor: 'blue'
                  },
                  {
                    label: 'Documents',
                    value: analytics.total_documents,
                    icon: FileText,
                    trend: '+5.2%',
                    trendUp: true,
                    color: 'from-emerald-600 to-emerald-700',
                    bgColor: 'emerald'
                  },
                  {
                    label: 'Avg Response',
                    value: `${analytics.avg_response_time}s`,
                    icon: Clock,
                    trend: '-0.3s',
                    trendUp: false,
                    color: 'from-purple-600 to-purple-700',
                    bgColor: 'purple'
                  },
                  {
                    label: 'Accuracy',
                    value: analytics.accuracy ? `${analytics.accuracy} %` : 'N/A',
                    icon: Target,
                    trend: '+2.1%',
                    trendUp: true,
                    color: 'from-amber-600 to-amber-700',
                    bgColor: 'amber'
                  }
                ].map((card, index) => (
                  <div key={index} className="group cursor-pointer transform hover:scale-105 transition-all duration-300">
                    <div className={`bg-gradient-to-br ${card.color} rounded-xl shadow-lg overflow-hidden`}>
                      <div className="p-6">
                        <div className="flex items-center justify-between mb-4">
                          <div className="p-3 rounded-lg">
                            <card.icon className="w-6 h-6 text-white" />
                          </div>
                          <div className={`flex items-center space-x-1 text-white text-opacity-80 text-sm font-medium ${card.trendUp ? 'text-green-300' : 'text-red-300'
                            }`}>
                            {card.trendUp ? <TrendingUp className="w-4 h-4" /> : <TrendingDown className="w-4 h-4" />}
                            <span>{card.trend}</span>
                          </div>
                        </div>
                        <p className="text-white text-opacity-80 text-sm mb-1">{card.label}</p>
                        <p className="text-white text-3xl font-bold">{card.value}</p>
                      </div>
                    </div>
                  </div>
                ))}
              </div>

              {/* Time Range and Filters */}
              <div className="mb-6 flex items-center justify-between">
                <div className="flex items-center space-x-3">
                  <div className={`inline-flex rounded-lg border ${theme.border} ${theme.card} p-1`}>
                    {['Day', 'Week', 'Month', 'Year'].map((range) => (
                      <button
                        key={range}
                        onClick={() => setTimeRange(range.toLowerCase())}
                        className={`px-4 py-2 text-sm font-medium rounded-md transition-all ${timeRange === range.toLowerCase()
                          ? 'bg-blue-600 text-white shadow-md'
                          : `${theme.textSecondary} ${theme.hover}`
                          }`}
                      >
                        {range}
                      </button>
                    ))}
                  </div>

                  <button className={`p-2 rounded-lg ${theme.hover} ${theme.border} border`}>
                    <Filter className={`w-4 h-4 ${theme.textSecondary}`} />
                  </button>

                  <button className={`p-2 rounded-lg ${theme.hover} ${theme.border} border`}>
                    <Download className={`w-4 h-4 ${theme.textSecondary}`} />
                  </button>
                </div>

                <div className="flex items-center space-x-2">
                  <Globe className={`w-4 h-4 ${theme.textSecondary}`} />
                  <span className={`text-sm ${theme.textSecondary}`}>Last updated: {new Date().toLocaleTimeString()}</span>
                </div>
              </div>

              {/* Charts Grid */}
              <div className="grid grid-cols-1 lg:grid-cols-2 gap-6 mb-8">
                {/* Query Volume Chart */}
                <div className={`${theme.card} rounded-xl shadow-lg p-6 hover:shadow-xl transition-shadow ${theme.border} border`}>
                  <div className="flex items-center justify-between mb-6">
                    <div className="flex items-center space-x-2">
                      <Activity className={`w-5 h-5 ${theme.text}`} />
                      <h2 className={`text-lg font-semibold ${theme.text}`}>Query Volume Trends</h2>
                    </div>
                    <select
                      className={`text-sm border rounded-lg px-3 py-2 focus:outline-none focus:ring-2 focus:ring-blue-500 ${darkMode ? 'bg-gray-700 border-gray-600 text-white' : 'bg-gray-50 border-gray-200 text-gray-900'
                        }`}
                      value={selectedMetric}
                      onChange={(e) => setSelectedMetric(e.target.value)}
                    >
                      <option value="queries">Query Count</option>
                      <option value="users">Active Users</option>
                      <option value="sessions">Sessions</option>
                    </select>
                  </div>
                  <ResponsiveContainer width="100%" height={320}>
                    <AreaChart data={analytics.trend_labels.map((d, i) => ({
                      day: d,
                      queries: analytics.query_trend[i],
                      users: Math.floor(analytics.query_trend[i] * 0.7),
                      sessions: analytics.query_trend[i]
                    }))}>
                      <defs>
                        <linearGradient id="colorQueries" x1="0" y1="0" x2="0" y2="1">
                          <stop offset="5%" stopColor="#3B82F6" stopOpacity={0.8} />
                          <stop offset="95%" stopColor="#3B82F6" stopOpacity={0} />
                        </linearGradient>
                      </defs>
                      <CartesianGrid strokeDasharray="3 3" stroke={theme.chartGrid} />
                      <XAxis dataKey="day" stroke={theme.chartText} />
                      <YAxis stroke={theme.chartText} />
                      <Tooltip
                        contentStyle={{
                          backgroundColor: darkMode ? '#1F2937' : '#FFFFFF',
                          border: 'none',
                          borderRadius: '8px',
                          boxShadow: '0 4px 6px rgba(0,0,0,0.1)',
                          color: darkMode ? '#FFFFFF' : '#111827'
                        }}
                      />
                      <Legend />
                      <Area
                        type="monotone"
                        dataKey={selectedMetric}
                        stroke="#3B82F6"
                        strokeWidth={2}
                        fillOpacity={1}
                        fill="url(#colorQueries)"
                      />
                    </AreaChart>
                  </ResponsiveContainer>
                </div>

                {/* Top Documents Chart */}
                <div className={`${theme.card} rounded-xl shadow-lg p-6 hover:shadow-xl transition-shadow ${theme.border} border`}>
                  <div className="flex items-center space-x-2 mb-6">
                    <BarChart3 className={`w-5 h-5 ${theme.text}`} />
                    <h2 className={`text-lg font-semibold ${theme.text}`}>Most Accessed Documents</h2>
                  </div>
                  <ResponsiveContainer width="100%" height={320}>
                    <BarChart data={analytics.top_docs_names.map((n, i) => ({
                      name: n.length > 15 ? n.substring(0, 15) + '...' : n,
                      count: analytics.top_docs_counts[i],
                      fullName: n
                    }))}>
                      <CartesianGrid strokeDasharray="3 3" stroke={theme.chartGrid} />
                      <XAxis dataKey="name" angle={-45} textAnchor="end" height={80} stroke={theme.chartText} />
                      <YAxis stroke={theme.chartText} />
                      <Tooltip
                        content={({ active, payload }) => {
                          if (active && payload && payload.length) {
                            return (
                              <div className={`${darkMode ? 'bg-gray-800 text-white' : 'bg-white text-gray-900'} p-3 rounded-lg shadow-lg border ${theme.border}`}>
                                <p className="font-medium">{payload[0].payload.fullName}</p>
                                <p className="text-blue-600">Accesses: {payload[0].value}</p>
                              </div>
                            );
                          }
                          return null;
                        }}
                      />
                      <Bar dataKey="count" radius={[4, 4, 0, 0]}>
                        {analytics.top_docs_counts.map((entry, index) => (
                          <Cell key={`cell-${index}`} fill={COLORS[index % COLORS.length]} />
                        ))}
                      </Bar>
                    </BarChart>
                  </ResponsiveContainer>
                </div>

                {/* Response Time Distribution */}
                <div className={`${theme.card} rounded-xl shadow-lg p-6 hover:shadow-xl transition-shadow ${theme.border} border`}>
                  <div className="flex items-center space-x-2 mb-6">
                    <PieChartIcon className={`w-5 h-5 ${theme.text}`} />
                    <h2 className={`text-lg font-semibold ${theme.text}`}>Response Time Distribution</h2>
                  </div>

                  {analytics.response_distribution?.some(item => item.value > 0) ? (
                    <>
                      <ResponsiveContainer width="100%" height={280}>
                        <PieChart>
                          <Pie
                            data={analytics.response_distribution.filter(item => item.value > 0)}
                            cx="50%"
                            cy="50%"
                            innerRadius={60}
                            outerRadius={90}
                            paddingAngle={2}
                            dataKey="value"
                            labelLine={false}
                            label={({ name, percent }) => {
                              const percentage = (percent * 100).toFixed(0);
                              return percentage > 0 ? `${name} (${percentage}%)` : '';
                            }}
                          >
                            {analytics.response_distribution
                              .filter(item => item.value > 0)
                              .map((entry, index) => (
                                <Cell
                                  key={`cell-${index}`}
                                  fill={COLORS[index % COLORS.length]}
                                />
                              ))
                            }
                          </Pie>
                          <Tooltip
                            formatter={(value) => [`${value} queries`, 'Count']}
                            contentStyle={{
                              backgroundColor: darkMode ? '#1F2937' : '#FFFFFF',
                              border: 'none',
                              borderRadius: '8px',
                              boxShadow: '0 4px 6px rgba(0,0,0,0.1)',
                              color: darkMode ? '#FFFFFF' : '#111827'
                            }}
                          />
                        </PieChart>
                      </ResponsiveContainer>

                      {/* Simple legend below chart */}
                      <div className="mt-4 flex flex-wrap gap-4 justify-center">
                        {analytics.response_distribution
                          .filter(item => item.value > 0)
                          .map((item, index) => (
                            <div key={index} className="flex items-center space-x-2">
                              <div
                                className="w-3 h-3 rounded-full"
                                style={{ backgroundColor: COLORS[index % COLORS.length] }}
                              />
                              <span className={`text-sm ${theme.text}`}>
                                {item.name}: {item.value} queries
                              </span>
                            </div>
                          ))
                        }
                      </div>
                    </>
                  ) : (
                    <div className="flex items-center justify-center h-64">
                      <p className={`${theme.textSecondary}`}>No response time data available yet</p>
                    </div>
                  )}
                </div>


                {/* User Satisfaction */}
                <div className={`${theme.card} rounded-xl shadow-lg p-6 hover:shadow-xl transition-shadow ${theme.border} border`}>
                  <div className="flex items-center space-x-2 mb-6">
                    <Star className={`w-5 h-5 ${theme.text}`} />
                    <h2 className={`text-lg font-semibold ${theme.text}`}>User Satisfaction Trend</h2>
                  </div>
                  <ResponsiveContainer width="100%" height={320}>
                    <LineChart data={[
                      { day: 'Mon', satisfaction: 85 },
                      { day: 'Tue', satisfaction: 88 },
                      { day: 'Wed', satisfaction: 92 },
                      { day: 'Thu', satisfaction: 87 },
                      { day: 'Fri', satisfaction: 91 },
                      { day: 'Sat', satisfaction: 94 },
                      { day: 'Sun', satisfaction: 90 }
                    ]}>
                      <CartesianGrid strokeDasharray="3 3" stroke={theme.chartGrid} />
                      <XAxis dataKey="day" stroke={theme.chartText} />
                      <YAxis domain={[0, 100]} stroke={theme.chartText} />
                      <Tooltip
                        contentStyle={{
                          backgroundColor: darkMode ? '#1F2937' : '#FFFFFF',
                          border: 'none',
                          borderRadius: '8px',
                          color: darkMode ? '#FFFFFF' : '#111827'
                        }}
                      />
                      <Legend />
                      <Line
                        type="monotone"
                        dataKey="satisfaction"
                        stroke="#10B981"
                        strokeWidth={2}
                        dot={{ fill: '#10B981', r: 4 }}
                      />
                    </LineChart>
                  </ResponsiveContainer>
                </div>
              </div>
            </>
          )}

          {/* Query Interface - Enhanced */}
          <div className={`${theme.card} rounded-xl shadow-lg overflow-hidden ${theme.border} border`}>
            <div className={`px-6 py-4 border-b ${theme.border} ${darkMode ? 'bg-gray-900' : 'bg-gray-50'}`}>
              <div className="flex items-center justify-between">
                <div className="flex items-center space-x-2">
                  <div className="p-2 bg-blue-100 dark:bg-blue-900 rounded-lg">
                    <MessageSquare className="w-5 h-5 text-blue-600 dark:text-blue-300" />
                  </div>
                  <h2 className={`text-lg font-semibold ${theme.text}`}>AI Query Assistant</h2>
                </div>
                <div className="flex items-center space-x-2">
                  <span className={`px-3 py-1 text-xs font-medium rounded-full ${darkMode ? 'bg-green-900 text-green-300' : 'bg-green-100 text-green-700'
                    }`}>
                    <span className="flex items-center space-x-1">
                      <Zap className="w-3 h-3" />
                      <span>Active</span>
                    </span>
                  </span>
                </div>
              </div>
            </div>

            <div className="p-6">
              <div className="space-y-4">
                <div className="relative">
                  <textarea
                    value={query}
                    onChange={(e) => setQuery(e.target.value)}
                    placeholder="Ask anything about your documents..."
                    className={`w-full px-4 py-3 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500 resize-none ${darkMode
                      ? 'bg-gray-700 border-gray-600 text-white placeholder-gray-400'
                      : 'bg-white border-gray-200 text-gray-900 placeholder-gray-500'
                      } border`}
                    rows={3}
                  />
                  {query && (
                    <button
                      onClick={() => setQuery('')}
                      className="absolute bottom-3 right-3 p-1 rounded-lg hover:bg-gray-200 dark:hover:bg-gray-600 transition-colors"
                    >
                      <CircleX className={`w-4 h-4 ${theme.textSecondary}`} />
                    </button>
                  )}
                </div>

                <div className="flex items-center justify-between">
                  {/* <div className="flex items-center space-x-6">
                    <div className="flex items-center space-x-3">
                      <span className={`text-sm font-medium ${theme.text}`}>Documents:</span>
                      <div className="flex items-center space-x-2">
                        {[3, 5, 7, 10].map((num) => (
                          <button
                            key={num}
                            onClick={() => setKValue(num)}
                            className={`w-10 h-10 rounded-lg flex items-center justify-center text-sm font-medium transition-all ${
                              kValue === num 
                                ? 'bg-blue-600 text-white shadow-md scale-110 ring-2 ring-blue-300' 
                                : `${darkMode ? 'bg-gray-700 text-gray-300 hover:bg-gray-600' : 'bg-gray-100 text-gray-600 hover:bg-gray-200'}`
                            }`}
                          >
                            {num}
                          </button>
                        ))}
                      </div>
                    </div>
                    <div className="flex items-center space-x-2">
                      <BookOpen className={`w-4 h-4 ${theme.textSecondary}`} />
                      <span className={`text-sm ${theme.textSecondary}`}>Context: {kValue} docs</span>
                    </div>
                  </div> */}
                  {/* Add History Toggle */}
                  <button
                    onClick={() => setShowHistory(!showHistory)}
                    className={`px-3 py-1.5 rounded-lg ${theme.hover} ${theme.border} border flex items-center space-x-2`}
                  >
                    <Clock className={`w-4 h-4 ${theme.textSecondary}`} />
                    <span className={`text-sm ${theme.textSecondary}`}>History</span>
                  </button>
                  <button
                    onClick={handleQuery}
                    disabled={loading || !query.trim()}
                    className="px-6 py-2.5 bg-gradient-to-r from-blue-600 to-blue-700 text-white rounded-lg hover:from-blue-700 hover:to-blue-800 disabled:from-gray-400 disabled:to-gray-500 disabled:cursor-not-allowed flex items-center space-x-2 shadow-lg hover:shadow-xl transition-all"
                  >
                    {loading ? (
                      <>
                        <div className="animate-spin rounded-full h-4 w-4 border-2 border-white border-t-transparent"></div>
                        <span>Processing...</span>
                      </>
                    ) : (
                      <>
                        <span>Ask Brahma</span>
                        <Send className="w-4 h-4" />
                      </>
                    )}
                  </button>
                </div>
              </div>

              {/* History Suggestions */}
              {showHistory && history.length > 0 && (
                <div className={` w-full mt-1 ${theme.card} border ${theme.border} rounded-lg shadow-xl max-h-60 overflow-y-auto`}>
                  {history.map((item, index) => (
                    <button
                      key={index}
                      onClick={() => {
                        setQuery(item.query);
                        setShowHistory(false);
                      }}
                      className={`w-full px-4 py-2 text-left ${theme.hover} flex items-center space-x-2 border-b ${theme.border} last:border-0`}
                    >
                      <MessageSquare className={`w-4 h-4 ${theme.textSecondary}`} />
                      <div className="flex-1">
                        <p className={`text-sm ${theme.text}`}>{item.query}</p>
                        <p className={`text-xs ${theme.textSecondary}`}>
                          {new Date(item.timestamp).toLocaleString()} • {item.docs_used} docs
                        </p>
                      </div>
                    </button>
                  ))}
                </div>
              )}

              {result && (
                <div className="mt-8 space-y-6 animate-fadeIn">
                  {/* Answer Section */}
                  <div className={`p-6 rounded-xl ${darkMode ? 'bg-blue-900/20 border-blue-800' : 'bg-blue-50 border-blue-200'
                    } border`}>
                    <div className="flex items-start space-x-3">
                      <div className={`p-2 rounded-lg ${darkMode ? 'bg-blue-800' : 'bg-blue-100'
                        }`}>
                        <MessageSquare className={`w-5 h-5 ${darkMode ? 'text-blue-300' : 'text-blue-600'
                          }`} />
                      </div>
                      <div className="flex-1">
                        <div className="flex items-center justify-between mb-2">
                          <h3 className={`text-sm font-medium ${darkMode ? 'text-blue-300' : 'text-blue-800'
                            }`}>Response</h3>
                          <div className="flex items-center space-x-2">
                            <button className={`p-1 rounded ${theme.hover}`}>
                              <ThumbsUp className={`w-4 h-4 ${theme.textSecondary}`} />
                            </button>
                            <button className={`p-1 rounded ${theme.hover}`}>
                              <ThumbsDown className={`w-4 h-4 ${theme.textSecondary}`} />
                            </button>
                          </div>
                        </div>
                        <p className={`leading-relaxed ${theme.text}`}>{result.answer}</p>
                      </div>
                    </div>
                  </div>

                  {/* Sources Section */}
                  {result.sources?.length > 0 && (
                    <div>
                      <div className="flex items-center justify-between mb-4">
                        <div className="flex items-center space-x-2">
                          <BookOpen className={`w-5 h-5 ${theme.text}`} />
                          <h3 className={`font-semibold ${theme.text}`}>Source Documents</h3>
                        </div>
                        <span className={`text-sm ${theme.textSecondary}`}>{result.sources.length} sources</span>
                      </div>
                      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                        {result.sources.map((source, i) => (
                          <div
                            key={i}
                            className={`group ${theme.card} ${theme.border} border rounded-lg hover:shadow-lg transition-all hover:border-blue-300 dark:hover:border-blue-700`}
                          >
                            <div className="p-4">
                              <div className="flex items-start space-x-3">
                                <div className={`p-2 rounded-lg ${darkMode ? 'bg-gray-700 group-hover:bg-blue-900' : 'bg-gray-100 group-hover:bg-blue-50'
                                  } transition-colors`}>
                                  <FileText className={`w-4 h-4 ${darkMode ? 'text-gray-400 group-hover:text-blue-400' : 'text-gray-600 group-hover:text-blue-600'
                                    }`} />
                                </div>
                                <div className="flex-1">
                                  <p className={`font-medium text-sm mb-1 ${darkMode ? 'text-blue-400' : 'text-blue-600'
                                    }`}>📄 {source.source}</p>
                                  <p className={`text-sm line-clamp-2 ${theme.textSecondary}`}>{source.content}</p>

                                </div>
                              </div>
                            </div>
                          </div>
                        ))}
                      </div>
                    </div>
                  )}
                </div>
              )}

            </div>
          </div>
          {/* {result?.graph} */}
          {result?.graph?.data?.length > 0 && (
            <div className="mt-6">
              <h3 className="text-lg font-semibold mb-4">{result.graph.title || 'Data Visualization'}</h3>
              <div className="bg-white dark:bg-gray-800 rounded-lg p-4">
                {result.graph.type?.toLowerCase() === 'bar' && (
                  <ResponsiveContainer width="100%" height={300}>
                    <BarChart data={result.graph.data}>
                      <CartesianGrid strokeDasharray="3 3" />
                      <XAxis dataKey={result.graph.x_key} label={{ value: result.graph.x_label, position: 'insideBottom', offset: -5 }} />
                      <YAxis label={{ value: result.graph.y_label, angle: -90, position: 'insideLeft' }} />
                      <Tooltip />
                      <Bar dataKey={result.graph.y_key} fill="#3B82F6" />
                    </BarChart>
                  </ResponsiveContainer>
                )}
                {result.graph.type?.toLowerCase() === 'pie' && (
                  <ResponsiveContainer width="100%" height={300}>
                    <PieChart>
                      <Pie
                        data={result.graph.data}
                        dataKey={result.graph.y_key}
                        nameKey={result.graph.x_key}
                        cx="50%"
                        cy="50%"
                        outerRadius={100}
                        // label={({ name, percent }) => `${name}: ${(percent * 100).toFixed(0)}%`}
                        label={({ payload, percent }) =>
                          `${payload[result.graph.x_key]} ${(percent * 100).toFixed(0)}%`
                        }
                      >
                        {result.graph.data.map((entry, index) => (
                          <Cell key={`cell-${index}`} fill={['#3B82F6', '#10B981', '#F59E0B', '#EF4444', '#8B5CF6', '#EC4899'][index % 6]} />
                        ))}
                      </Pie>
                      <Tooltip />
                    </PieChart>
                  </ResponsiveContainer>
                )}
                {result.graph.type?.toLowerCase() === 'line' && (
                  <ResponsiveContainer width="100%" height={300}>
                    <LineChart data={result.graph.data}>
                      <CartesianGrid strokeDasharray="3 3" />
                      <XAxis dataKey={result.graph.x_key} label={{ value: result.graph.x_label, position: 'insideBottom', offset: -5 }} />
                      <YAxis label={{ value: result.graph.y_label, angle: -90, position: 'insideLeft' }} />
                      <Tooltip />
                      <Line type="monotone" dataKey={result.graph.y_key} stroke="#3B82F6" strokeWidth={2} />
                    </LineChart>
                  </ResponsiveContainer>
                )}
                {result.graph.type?.toLowerCase() === 'area' && (
                  <ResponsiveContainer width="100%" height={300}>
                    <AreaChart data={result.graph.data}>
                      <defs>
                        <linearGradient id="colorGradient" x1="0" y1="0" x2="0" y2="1">
                          <stop offset="5%" stopColor="#3B82F6" stopOpacity={0.8} />
                          <stop offset="95%" stopColor="#3B82F6" stopOpacity={0} />
                        </linearGradient>
                      </defs>
                      <CartesianGrid strokeDasharray="3 3" />
                      <XAxis dataKey={result.graph.x_key} />
                      <YAxis />
                      <Tooltip />
                      <Area type="monotone" dataKey={result.graph.y_key} stroke="#3B82F6" fill="url(#colorGradient)" />
                    </AreaChart>
                  </ResponsiveContainer>
                )}
              </div>
              {result.graph.description && (
                <p className="text-sm text-gray-500 mt-2">{result.graph.description}</p>
              )}
            </div>
          )}
        </div>
      </div>
    </div>
  );
}

export default App;