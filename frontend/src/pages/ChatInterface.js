import React, { useState, useRef, useEffect } from 'react';
import { 
  Send, 
  Image, 
  Video, 
  FileUp, 
  Bot, 
  User, 
  Loader2, 
  Search,
  Database,
  Brain,
  Clock,
  PlayCircle,
  Upload,
  X,
  Paperclip,
  FolderOpen,
  HardDrive,
  Download,
  FileText,
  CheckCircle
} from 'lucide-react';
import toast from 'react-hot-toast';

const ChatInterface = () => {
  const [messages, setMessages] = useState([
    {
      id: 1,
      type: 'assistant',
      content: 'Xin chào! Tôi là AI Assistant cho cuộc thi AI Challenge 2025. Hãy upload hình ảnh/video hoặc nhập câu hỏi để tìm kiếm trong dataset.',
      timestamp: new Date()
    }
  ]);
  const [inputText, setInputText] = useState('');
  const [selectedDataset, setSelectedDataset] = useState('lifelog_2025');
  const [selectedModel, setSelectedModel] = useState('custom_trained');
  const [topK, setTopK] = useState(20); // Top K results
  const [queryType, setQueryType] = useState('textual_kis'); // Query type for competition
  const [isProcessing, setIsProcessing] = useState(false);
  const [progress, setProgress] = useState([]);
  const [uploadedFiles, setUploadedFiles] = useState([]);
  const [dataFiles, setDataFiles] = useState([]);
  const [showDataUpload, setShowDataUpload] = useState(false);
  const [dragOver, setDragOver] = useState(false);
  
  const fileInputRef = useRef(null);
  const videoInputRef = useRef(null);
  const dataInputRef = useRef(null);
  const messagesEndRef = useRef(null);
  const dropZoneRef = useRef(null);

  const datasets = [
    { id: 'lifelog_2025', name: 'Lifelog 2025 Dataset', size: '50TB', videos: '10,000+' },
    { id: 'vbs_2025', name: 'Video Browser Showdown 2025', size: '30TB', videos: '8,000+' },
    { id: 'lsc_dataset', name: 'LSC Challenge Dataset', size: '25TB', videos: '6,500+' },
    { id: 'custom_dataset', name: 'Custom Dataset (Uploaded)', size: 'Variable', videos: 'User Data' }
  ];

  const models = [
    { id: 'custom_trained', name: 'Custom Trained Model', desc: 'Được train riêng cho cuộc thi' },
    { id: 'multimodal_v1', name: 'Multimodal V1', desc: 'Video + Text analysis' },
    { id: 'vision_transformer', name: 'Vision Transformer', desc: 'Advanced image understanding' },
    { id: 'clip_model', name: 'CLIP Model', desc: 'Image-Text matching' }
  ];

  const topKOptions = [1, 5, 10, 20, 50, 100];
  
  const queryTypes = [
    { id: 'textual_kis', name: 'Textual KIS', desc: 'Text-based Known Item Search' },
    { id: 'video_kis', name: 'Video KIS', desc: 'Video-based Known Item Search' },
    { id: 'qa', name: 'Q&A', desc: 'Question & Answer format' }
  ];

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages, progress]);

  const addProgressLog = (message, type = 'info') => {
    const log = {
      id: Date.now(),
      message,
      type,
      timestamp: new Date()
    };
    setProgress(prev => [...prev, log]);
  };

  const generateMockResults = (count) => {
    const results = [];
    const videos = ['L01_V003', 'L01_V008', 'L02_V015', 'L03_V001', 'L03_V012', 'L04_V007', 'L05_V022', 'L06_V011'];
    
    for (let i = 0; i < count; i++) {
      const video = videos[i % videos.length];
      const frameStart = Math.floor(Math.random() * 5000) + 100;
      const frameEnd = frameStart + Math.floor(Math.random() * 200) + 50;
      const confidence = 0.95 - (i * 0.02) - Math.random() * 0.1;
      
      results.push({
        video_name: video + (i > 7 ? `_${Math.floor(i/8)}` : ''),
        frame_start: frameStart,
        frame_end: frameEnd,
        timestamp_start: `${Math.floor(frameStart/30/60).toString().padStart(2,'0')}:${Math.floor((frameStart/30)%60).toString().padStart(2,'0')}:${Math.floor((frameStart%30)*33.33).toString().padStart(2,'0')}`,
        timestamp_end: `${Math.floor(frameEnd/30/60).toString().padStart(2,'0')}:${Math.floor((frameEnd/30)%60).toString().padStart(2,'0')}:${Math.floor((frameEnd%30)*33.33).toString().padStart(2,'0')}`,
        dataset: selectedDataset,
        confidence: Math.max(0.1, confidence),
        description: `Cảnh phù hợp với truy vấn - ranking #${i+1}`,
        answer: queryType === 'qa' ? Math.floor(Math.random() * 1000).toString() : null
      });
    }
    
    return results.sort((a, b) => b.confidence - a.confidence);
  };

  const simulateAnalysis = async (query, files = []) => {
    setProgress([]);
    addProgressLog('🚀 Bắt đầu phân tích...', 'info');
    
    await new Promise(resolve => setTimeout(resolve, 800));
    
    if (files.length > 0) {
      for (const file of files) {
        if (file.type.startsWith('image/')) {
          addProgressLog(`📸 Đang phân tích hình ảnh: ${file.name}`, 'info');
          await new Promise(resolve => setTimeout(resolve, 1000));
          addProgressLog('🔍 Đã nhận diện đối tượng và bối cảnh trong ảnh', 'success');
        } else if (file.type.startsWith('video/')) {
          addProgressLog(`🎬 Đang phân tích video: ${file.name}`, 'info');
          await new Promise(resolve => setTimeout(resolve, 1500));
          addProgressLog('🎞️ Đã trích xuất key frames từ video', 'success');
          await new Promise(resolve => setTimeout(resolve, 800));
          addProgressLog('🧠 Đã phân tích nội dung từng frame', 'success');
        }
      }
    }
    
    if (query) {
      addProgressLog(`🧠 Đang xử lý truy vấn: "${query}"`, 'info');
      await new Promise(resolve => setTimeout(resolve, 1000));
      addProgressLog('✅ Đã hiểu ý nghĩa câu hỏi', 'success');
    }
    
    await new Promise(resolve => setTimeout(resolve, 1000));
    addProgressLog(`🗄️ Đang tìm kiếm trong dataset: ${datasets.find(d => d.id === selectedDataset)?.name}`, 'info');
    
    await new Promise(resolve => setTimeout(resolve, 1500));
    addProgressLog(`⚡ Đang so sánh với hàng nghìn video clips (Top ${topK})...`, 'info');
    
    await new Promise(resolve => setTimeout(resolve, 1200));
    addProgressLog(`🎯 Tìm thấy ${topK} video phù hợp nhất!`, 'success');
    
    await new Promise(resolve => setTimeout(resolve, 800));
    addProgressLog('✅ Hoàn thành phân tích!', 'success');

    return {
      results: generateMockResults(topK),
      query_time: 4.2 + (files.length * 1.5),
      total_frames_searched: 250000 + (files.length * 50000),
      input_type: files.length > 0 ? 'multimodal' : 'text',
      query_type: queryType,
      top_k: topK
    };
  };

  const handleSendMessage = async () => {
    if (!inputText.trim() && uploadedFiles.length === 0) return;

    const userMessage = {
      id: Date.now(),
      type: 'user',
      content: inputText || `Đã upload ${uploadedFiles.length} file(s)`,
      files: uploadedFiles,
      timestamp: new Date()
    };

    setMessages(prev => [...prev, userMessage]);
    setInputText('');
    const currentFiles = [...uploadedFiles];
    setUploadedFiles([]);
    setIsProcessing(true);

    try {
      const results = await simulateAnalysis(inputText, currentFiles);
      
      const assistantMessage = {
        id: Date.now() + 1,
        type: 'assistant',
        content: `Đã tìm thấy Top ${topK} video phù hợp:`,
        results: results,
        timestamp: new Date()
      };

      setMessages(prev => [...prev, assistantMessage]);
      toast.success(`Tìm thấy ${results.results.length} video phù hợp!`);
    } catch (error) {
      toast.error('Có lỗi xảy ra khi phân tích');
      addProgressLog('❌ Lỗi khi phân tích', 'error');
    } finally {
      setIsProcessing(false);
    }
  };

  const exportToCSV = (results, queryId) => {
    if (!results || !results.results || results.results.length === 0) {
      toast.error('Không có kết quả để export');
      return;
    }

    let csvContent = '';
    let filename = '';

    if (results.query_type === 'qa') {
      // Format for Q&A: video_name, frame_idx, answer
      csvContent = results.results.map(result => 
        `${result.video_name},${result.frame_start},${result.answer || ''}`
      ).join('\n');
      filename = `query_${queryId}_qa_results.csv`;
    } else {
      // Format for KIS: video_name, frame_idx
      csvContent = results.results.map(result => 
        `${result.video_name},${result.frame_start}`
      ).join('\n');
      filename = `query_${queryId}_kis_results.csv`;
    }

    // Create and download file
    const blob = new Blob([csvContent], { type: 'text/csv;charset=utf-8;' });
    const link = document.createElement('a');
    const url = URL.createObjectURL(blob);
    link.setAttribute('href', url);
    link.setAttribute('download', filename);
    link.style.visibility = 'hidden';
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);

    toast.success(`Đã export ${results.results.length} kết quả thành ${filename}`);
  };

  const handleFileUpload = (files, isDataFile = false) => {
    const fileList = Array.from(files);
    
    if (isDataFile) {
      fileList.forEach(file => {
        if (file.size > 100 * 1024 * 1024) {
          toast.error(`File ${file.name} quá lớn (max 100MB)`);
          return;
        }
        
        const dataFile = {
          id: Date.now() + Math.random(),
          file: file,
          name: file.name,
          size: file.size,
          type: file.type,
          uploadTime: new Date()
        };
        
        setDataFiles(prev => [...prev, dataFile]);
        toast.success(`Đã upload data file: ${file.name}`);
      });
    } else {
      fileList.forEach(file => {
        if (file.type.startsWith('image/') || file.type.startsWith('video/')) {
          if (file.size > 50 * 1024 * 1024) {
            toast.error(`File ${file.name} quá lớn (max 50MB)`);
            return;
          }
          
          const mediaFile = {
            id: Date.now() + Math.random(),
            file: file,
            name: file.name,
            size: file.size,
            type: file.type,
            preview: file.type.startsWith('image/') ? URL.createObjectURL(file) : null
          };
          
          setUploadedFiles(prev => [...prev, mediaFile]);
          toast.success(`Đã upload: ${file.name}`);
        } else {
          toast.error(`File type không hỗ trợ: ${file.name}`);
        }
      });
    }
  };

  const removeUploadedFile = (fileId) => {
    setUploadedFiles(prev => prev.filter(f => f.id !== fileId));
  };

  const removeDataFile = (fileId) => {
    setDataFiles(prev => prev.filter(f => f.id !== fileId));
  };

  const handleDragOver = (e) => {
    e.preventDefault();
    setDragOver(true);
  };

  const handleDragLeave = (e) => {
    e.preventDefault();
    setDragOver(false);
  };

  const handleDrop = (e) => {
    e.preventDefault();
    setDragOver(false);
    const files = Array.from(e.dataTransfer.files);
    handleFileUpload(files);
  };

  const formatFileSize = (bytes) => {
    if (bytes === 0) return '0 Bytes';
    const k = 1024;
    const sizes = ['Bytes', 'KB', 'MB', 'GB'];
    const i = Math.floor(Math.log(bytes) / Math.log(k));
    return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i];
  };

  const ResultCard = ({ result, index }) => (
    <div className="bg-gray-50 rounded-lg p-4 mb-3 border border-gray-200">
      <div className="flex items-center justify-between mb-2">
        <div className="flex items-center">
          <PlayCircle className="h-5 w-5 text-primary-600 mr-2" />
          <span className="font-semibold text-gray-900">{result.video_name}</span>
          <span className="ml-2 text-sm bg-primary-100 text-primary-700 px-2 py-1 rounded">
            #{index + 1}
          </span>
        </div>
        <span className="text-sm font-medium text-success-600">
          {(result.confidence * 100).toFixed(1)}%
        </span>
      </div>
      
      <div className="grid grid-cols-2 gap-4 text-sm text-gray-600 mb-2">
        <div>
          <span className="font-medium">Frame:</span> {result.frame_start} - {result.frame_end}
        </div>
        <div>
          <span className="font-medium">Thời gian:</span> {result.timestamp_start} - {result.timestamp_end}
        </div>
      </div>
      
      {result.answer && (
        <div className="text-sm text-gray-600 mb-2">
          <span className="font-medium">Answer:</span> {result.answer}
        </div>
      )}
      
      <p className="text-sm text-gray-700 mb-2">{result.description}</p>
      
      <div className="flex items-center justify-between text-xs text-gray-500">
        <span>Dataset: {result.dataset}</span>
        <button className="text-primary-600 hover:text-primary-700 font-medium">
          Xem video →
        </button>
      </div>
    </div>
  );

  return (
    <div className="flex h-screen bg-gray-50">
      {/* Sidebar - Model & Dataset Selection */}
      <div className="w-80 bg-white border-r border-gray-200 p-4 overflow-y-auto">
        <div className="mb-6">
          <h2 className="text-lg font-semibold text-gray-900 mb-4 flex items-center">
            <Brain className="h-5 w-5 mr-2 text-primary-600" />
            AI Challenge 2025
          </h2>
          
          {/* Dataset Selection */}
          <div className="mb-4">
            <label className="block text-sm font-medium text-gray-700 mb-2">
              <Database className="h-4 w-4 inline mr-1" />
              Dataset
            </label>
            <select
              value={selectedDataset}
              onChange={(e) => setSelectedDataset(e.target.value)}
              className="w-full p-2 border border-gray-300 rounded-lg text-sm"
            >
              {datasets.map(dataset => (
                <option key={dataset.id} value={dataset.id}>
                  {dataset.name} ({dataset.videos} videos)
                </option>
              ))}
            </select>
          </div>

          {/* Model Selection */}
          <div className="mb-4">
            <label className="block text-sm font-medium text-gray-700 mb-2">
              <Bot className="h-4 w-4 inline mr-1" />
              AI Model
            </label>
            <select
              value={selectedModel}
              onChange={(e) => setSelectedModel(e.target.value)}
              className="w-full p-2 border border-gray-300 rounded-lg text-sm"
            >
              {models.map(model => (
                <option key={model.id} value={model.id}>
                  {model.name}
                </option>
              ))}
            </select>
            <p className="text-xs text-gray-500 mt-1">
              {models.find(m => m.id === selectedModel)?.desc}
            </p>
          </div>

          {/* Query Type Selection */}
          <div className="mb-4">
            <label className="block text-sm font-medium text-gray-700 mb-2">
              <Search className="h-4 w-4 inline mr-1" />
              Query Type
            </label>
            <select
              value={queryType}
              onChange={(e) => setQueryType(e.target.value)}
              className="w-full p-2 border border-gray-300 rounded-lg text-sm"
            >
              {queryTypes.map(type => (
                <option key={type.id} value={type.id}>
                  {type.name}
                </option>
              ))}
            </select>
            <p className="text-xs text-gray-500 mt-1">
              {queryTypes.find(t => t.id === queryType)?.desc}
            </p>
          </div>

          {/* Top K Selection */}
          <div className="mb-4">
            <label className="block text-sm font-medium text-gray-700 mb-2">
              <FileText className="h-4 w-4 inline mr-1" />
              Top K Results
            </label>
            <select
              value={topK}
              onChange={(e) => setTopK(Number(e.target.value))}
              className="w-full p-2 border border-gray-300 rounded-lg text-sm"
            >
              {topKOptions.map(k => (
                <option key={k} value={k}>
                  Top {k} kết quả
                </option>
              ))}
            </select>
            <p className="text-xs text-gray-500 mt-1">
              Tối đa 100 kết quả cho cuộc thi
            </p>
          </div>

          {/* Data Upload Section */}
          <div className="mb-4">
            <button
              onClick={() => setShowDataUpload(!showDataUpload)}
              className="w-full flex items-center justify-between p-3 bg-blue-50 hover:bg-blue-100 rounded-lg text-sm font-medium text-blue-700 transition-colors"
            >
              <div className="flex items-center">
                <HardDrive className="h-4 w-4 mr-2" />
                Data Files ({dataFiles.length})
              </div>
              <FolderOpen className="h-4 w-4" />
            </button>
            
            {showDataUpload && (
              <div className="mt-2 p-3 border border-gray-200 rounded-lg bg-gray-50">
                <div className="mb-2">
                  <button
                    onClick={() => dataInputRef.current?.click()}
                    className="w-full p-2 border-2 border-dashed border-gray-300 rounded-lg text-sm text-gray-600 hover:border-blue-400 hover:text-blue-600 transition-colors"
                  >
                    <Upload className="h-4 w-4 inline mr-2" />
                    Upload Dataset Files
                  </button>
                  <input
                    ref={dataInputRef}
                    type="file"
                    multiple
                    onChange={(e) => handleFileUpload(e.target.files, true)}
                    className="hidden"
                  />
                </div>
                
                {dataFiles.length > 0 && (
                  <div className="space-y-1 max-h-32 overflow-y-auto">
                    {dataFiles.map(file => (
                      <div key={file.id} className="flex items-center justify-between p-2 bg-white rounded text-xs">
                        <div className="flex-1 truncate">
                          <span className="font-medium">{file.name}</span>
                          <span className="text-gray-500 ml-1">({formatFileSize(file.size)})</span>
                        </div>
                        <button
                          onClick={() => removeDataFile(file.id)}
                          className="text-red-500 hover:text-red-700 ml-2"
                        >
                          <X className="h-3 w-3" />
                        </button>
                      </div>
                    ))}
                  </div>
                )}
              </div>
            )}
          </div>
        </div>

        {/* Progress Logs */}
        {progress.length > 0 && (
          <div className="bg-gray-50 rounded-lg p-3 max-h-64 overflow-y-auto">
            <h3 className="text-sm font-medium text-gray-700 mb-2 flex items-center">
              <Clock className="h-4 w-4 mr-1" />
              Progress Logs
            </h3>
            {progress.map(log => (
              <div key={log.id} className="text-xs mb-1 flex items-start">
                <span className="text-gray-400 mr-2 min-w-[50px]">
                  {log.timestamp.toLocaleTimeString()}
                </span>
                <span className={`${
                  log.type === 'success' ? 'text-success-600' :
                  log.type === 'error' ? 'text-error-600' : 'text-gray-600'
                }`}>
                  {log.message}
                </span>
              </div>
            ))}
          </div>
        )}
      </div>

      {/* Main Chat Area */}
      <div className="flex-1 flex flex-col">
        {/* Messages */}
        <div className="flex-1 overflow-y-auto p-4 space-y-4">
          {messages.map(message => (
            <div key={message.id} className={`flex ${
              message.type === 'user' ? 'justify-end' : 'justify-start'
            }`}>
              <div className={`max-w-3xl rounded-lg p-4 ${
                message.type === 'user' 
                  ? 'bg-primary-600 text-white' 
                  : 'bg-white border border-gray-200 shadow-sm'
              }`}>
                <div className="flex items-start">
                  <div className={`mr-3 ${
                    message.type === 'user' ? 'text-primary-100' : 'text-gray-400'
                  }`}>
                    {message.type === 'user' ? <User className="h-5 w-5" /> : <Bot className="h-5 w-5" />}
                  </div>
                  <div className="flex-1">
                    <p className="text-sm">{message.content}</p>
                    
                    {message.files && message.files.length > 0 && (
                      <div className="mt-2 space-y-2">
                        {message.files.map(file => (
                          <div key={file.id} className="p-2 bg-white bg-opacity-10 rounded flex items-center">
                            {file.type.startsWith('image/') ? (
                              <Image className="h-4 w-4 mr-2" />
                            ) : (
                              <Video className="h-4 w-4 mr-2" />
                            )}
                            <span className="text-xs">{file.name}</span>
                            {file.preview && (
                              <img src={file.preview} alt="preview" className="w-8 h-8 object-cover rounded ml-2" />
                            )}
                          </div>
                        ))}
                      </div>
                    )}
                    
                    {message.results && (
                      <div className="mt-4">
                        <div className="mb-3 p-3 bg-gray-50 rounded-lg">
                          <div className="flex items-center justify-between mb-2">
                            <div className="text-sm text-gray-600">
                              <strong>Thống kê:</strong> Tìm kiếm trong {message.results.total_frames_searched?.toLocaleString()} frames 
                              trong {message.results.query_time}s ({message.results.input_type})
                            </div>
                            <button
                              onClick={() => exportToCSV(message.results, message.id)}
                              className="flex items-center px-3 py-1 bg-green-600 text-white text-xs rounded-lg hover:bg-green-700 transition-colors"
                            >
                              <Download className="h-3 w-3 mr-1" />
                              Export CSV
                            </button>
                          </div>
                          <div className="text-xs text-gray-500">
                            Query Type: {message.results.query_type} | Top {message.results.top_k} kết quả
                          </div>
                        </div>
                        {message.results.results.map((result, index) => (
                          <ResultCard key={index} result={result} index={index} />
                        ))}
                      </div>
                    )}
                    
                    <p className="text-xs opacity-70 mt-2">
                      {message.timestamp.toLocaleTimeString()}
                    </p>
                  </div>
                </div>
              </div>
            </div>
          ))}
          
          {isProcessing && (
            <div className="flex justify-start">
              <div className="bg-white border border-gray-200 shadow-sm rounded-lg p-4 max-w-md">
                <div className="flex items-center">
                  <Bot className="h-5 w-5 text-gray-400 mr-3" />
                  <div className="flex items-center">
                    <Loader2 className="h-4 w-4 animate-spin mr-2" />
                    <span className="text-sm text-gray-600">Đang phân tích...</span>
                  </div>
                </div>
              </div>
            </div>
          )}
          <div ref={messagesEndRef} />
        </div>

        {/* Uploaded Files Preview */}
        {uploadedFiles.length > 0 && (
          <div className="border-t border-gray-200 bg-gray-50 p-3">
            <div className="flex items-center mb-2">
              <Paperclip className="h-4 w-4 text-gray-500 mr-2" />
              <span className="text-sm text-gray-700 font-medium">Files đã upload ({uploadedFiles.length})</span>
            </div>
            <div className="flex flex-wrap gap-2">
              {uploadedFiles.map(file => (
                <div key={file.id} className="flex items-center bg-white p-2 rounded-lg border border-gray-200">
                  {file.type.startsWith('image/') ? (
                    <Image className="h-4 w-4 text-blue-500 mr-2" />
                  ) : (
                    <Video className="h-4 w-4 text-green-500 mr-2" />
                  )}
                  <span className="text-xs text-gray-700 max-w-[100px] truncate">{file.name}</span>
                  {file.preview && (
                    <img src={file.preview} alt="preview" className="w-6 h-6 object-cover rounded ml-2" />
                  )}
                  <button
                    onClick={() => removeUploadedFile(file.id)}
                    className="text-red-500 hover:text-red-700 ml-2"
                  >
                    <X className="h-3 w-3" />
                  </button>
                </div>
              ))}
            </div>
          </div>
        )}

        {/* Input Area */}
        <div 
          className={`border-t border-gray-200 bg-white p-4 ${dragOver ? 'bg-blue-50 border-blue-300' : ''}`}
          onDragOver={handleDragOver}
          onDragLeave={handleDragLeave}
          onDrop={handleDrop}
          ref={dropZoneRef}
        >
          {dragOver && (
            <div className="absolute inset-0 bg-blue-100 bg-opacity-50 flex items-center justify-center pointer-events-none z-10">
              <div className="text-blue-600 font-medium">
                📁 Thả files vào đây để upload
              </div>
            </div>
          )}
          
          <div className="flex items-center space-x-2">
            <button
              onClick={() => fileInputRef.current?.click()}
              className="p-2 text-gray-400 hover:text-gray-600 transition-colors"
              disabled={isProcessing}
              title="Upload ảnh"
            >
              <Image className="h-5 w-5" />
            </button>
            
            <button
              onClick={() => videoInputRef.current?.click()}
              className="p-2 text-gray-400 hover:text-gray-600 transition-colors"
              disabled={isProcessing}
              title="Upload video"
            >
              <Video className="h-5 w-5" />
            </button>
            
            <div className="flex-1 relative">
              <input
                type="text"
                value={inputText}
                onChange={(e) => setInputText(e.target.value)}
                onKeyPress={(e) => e.key === 'Enter' && !isProcessing && handleSendMessage()}
                placeholder="Nhập câu hỏi, mô tả cảnh cần tìm, hoặc upload file..."
                className="w-full p-3 pr-12 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary-500 focus:border-primary-500"
                disabled={isProcessing}
              />
            </div>
            
            <button
              onClick={handleSendMessage}
              disabled={(!inputText.trim() && uploadedFiles.length === 0) || isProcessing}
              className="p-3 bg-primary-600 text-white rounded-lg hover:bg-primary-700 disabled:opacity-50 disabled:cursor-not-allowed transition-colors"
            >
              {isProcessing ? (
                <Loader2 className="h-5 w-5 animate-spin" />
              ) : (
                <Send className="h-5 w-5" />
              )}
            </button>
          </div>
          
          <input
            ref={fileInputRef}
            type="file"
            accept="image/*"
            multiple
            onChange={(e) => handleFileUpload(e.target.files)}
            className="hidden"
          />
          
          <input
            ref={videoInputRef}
            type="file"
            accept="video/*"
            multiple
            onChange={(e) => handleFileUpload(e.target.files)}
            className="hidden"
          />
        </div>
      </div>
    </div>
  );
};

export default ChatInterface; 