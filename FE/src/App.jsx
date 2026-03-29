import { useState, useRef, useEffect } from 'react'
import axios from 'axios'
import { Send, Upload, FileText, Loader2, User, Bot, Database, BrainCircuit, CheckCircle2 } from 'lucide-react'

const API_BASE_URL = import.meta.env.REACT_APP_API_BASE_URL 

function App() {
  const [messages, setMessages] = useState([
    { role: 'bot', content: 'Xin chào! Tôi là trợ lý RAG. Hãy tải tài liệu lên và hỏi tôi bất cứ điều gì.' }
  ])
  const [input, setInput] = useState('')
  const [isLoading, setIsLoading] = useState(false)
  const [isUploading, setIsUploading] = useState(false)
  const [uploadStatus, setUploadStatus] = useState('')
  const [dbStatus, setDbStatus] = useState({ status: 'checking', message: 'Đang kiểm tra DB...' })
  const [modelStatus, setModelStatus] = useState({ status: 'checking', message: 'Đang kiểm tra Model...' })
  const [uploadedDocs, setUploadedDocs] = useState([])
  const [selectedDocs, setSelectedDocs] = useState([])
  const messagesEndRef = useRef(null)
  const fileInputRef = useRef(null)

  const fetchDocuments = async () => {
    try {
      const response = await axios.get(`${API_BASE_URL}/documents`)
      const docs = response.data.documents
      setUploadedDocs(docs)
      // Mặc định chọn tất cả khi mới load hoặc refresh
      setSelectedDocs(docs)
    } catch (error) {
      console.error('Lỗi khi lấy danh sách tài liệu:', error)
    }
  }

  const toggleSelectAll = () => {
    if (selectedDocs.length === uploadedDocs.length) {
      setSelectedDocs([])
    } else {
      setSelectedDocs([...uploadedDocs])
    }
  }

  const toggleSelectDoc = (doc) => {
    if (selectedDocs.includes(doc)) {
      setSelectedDocs(selectedDocs.filter(d => d !== doc))
    } else {
      setSelectedDocs([...selectedDocs, doc])
    }
  }

  useEffect(() => {
    const checkSystemStatus = async () => {
      try {
        await axios.get(`${API_BASE_URL}/check-db`)
        setDbStatus({ status: 'ok', message: 'Qdrant DB' })
      } catch (error) {
        setDbStatus({ status: 'error', message: 'Qdrant DB' })
      }
      try {
        await axios.get(`${API_BASE_URL}/check-model`)
        setModelStatus({ status: 'ok', message: 'Gemini Model' })
      } catch (error) {
        setModelStatus({ status: 'error', message: 'Gemini Model' })
      }
    }
    checkSystemStatus()
    fetchDocuments()
  }, [])

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' })
  }

  useEffect(() => {
    scrollToBottom()
  }, [messages])

  const handleSend = async () => {
    if (!input.trim() || isLoading) return

    const userMessage = { role: 'user', content: input }
    setMessages(prev => [...prev, userMessage])
    setInput('')
    setIsLoading(true)

    try {
      const response = await axios.post(`${API_BASE_URL}/query`, { 
        query: input,
        filenames: selectedDocs 
      })
      const botMessage = { role: 'bot', content: response.data.answer }
      setMessages(prev => [...prev, botMessage])
    } catch (error) {
      console.error('Lỗi khi truy vấn:', error)
      setMessages(prev => [...prev, { 
        role: 'bot', 
        content: 'Xin lỗi, đã có lỗi xảy ra khi xử lý câu hỏi của bạn. Vui lòng thử lại.' 
      }])
    } finally {
      setIsLoading(false)
    }
  }

  const handleFileUpload = async (event) => {
    const file = event.target.files[0]
    if (!file) return

    const formData = new FormData()
    formData.append('file', file)

    setIsUploading(true)
    setUploadStatus('Đang tải tài liệu lên...')

    try {
      await axios.post(`${API_BASE_URL}/upload`, formData, { headers: { 'Content-Type': 'multipart/form-data' } })
      setUploadStatus(`Thành công: ${file.name}`)
      setMessages(prev => [...prev, { 
        role: 'bot', 
        content: `Đã xử lý xong tài liệu: **${file.name}**. Bạn có thể đặt câu hỏi về nội dung này.` 
      }])
      // Refresh list
      fetchDocuments()
    } catch (error) {
      console.error('Lỗi khi tải file:', error)
      setUploadStatus('Lỗi khi tải tài liệu.')
    } finally {
      setIsUploading(false)
      if (fileInputRef.current) fileInputRef.current.value = ''
    }
  }

  const StatusIndicator = ({ status, message }) => (
    <div className="flex items-center gap-2 text-xs font-medium">
      {status === 'checking' && <Loader2 className="w-4 h-4 text-yellow-400 animate-spin" />}
      {status === 'ok' && <div className="w-2.5 h-2.5 bg-green-500 rounded-full" />}
      {status === 'error' && <div className="w-2.5 h-2.5 bg-red-500 rounded-full" />}
      <span className={status === 'error' ? 'text-red-400' : 'text-gray-400'}>{message}</span>
    </div>
  )

  return (
    <div className="flex h-screen bg-gray-900 text-gray-100 overflow-hidden font-sans">
      {/* Sidebar */}
      <div className="w-80 bg-gray-800 border-r border-gray-700 p-6 flex flex-col">
        <h2 className="text-xl font-bold mb-6 flex items-center gap-2">
          <FileText className="text-blue-400" />
          Tài liệu RAG
        </h2>
        
        <div className="flex-1 overflow-y-auto space-y-6">
          {/* Upload Area */}
          <div className="bg-gray-700/50 border-2 border-dashed border-gray-600 rounded-xl p-6 text-center transition-hover hover:border-blue-500/50 group">
            <input type="file" className="hidden" accept=".pdf,.docx" onChange={handleFileUpload} ref={fileInputRef} />
            <button onClick={() => fileInputRef.current.click()} disabled={isUploading} className="flex flex-col items-center gap-2 w-full">
              {isUploading ? <Loader2 className="w-8 h-8 text-blue-400 animate-spin" /> : <Upload className="w-8 h-8 text-gray-400 group-hover:text-blue-400 transition-colors" />}
              <div className="text-xs font-medium">{isUploading ? 'Đang xử lý...' : 'Tải lên PDF hoặc DOCX'}</div>
            </button>
          </div>
          {uploadStatus && <p className={`text-[10px] text-center ${uploadStatus.includes('Lỗi') ? 'text-red-400' : 'text-green-400'}`}>{uploadStatus}</p>}

          {/* Document List */}
          <div>
            <div className="flex items-center justify-between mb-3">
              <h3 className="text-xs font-semibold text-gray-500 uppercase tracking-wider flex items-center gap-2">
                <input 
                  type="checkbox" 
                  className="w-3.5 h-3.5 rounded border-gray-600 bg-gray-700 text-blue-500 focus:ring-blue-500 cursor-pointer"
                  checked={uploadedDocs.length > 0 && selectedDocs.length === uploadedDocs.length}
                  onChange={toggleSelectAll}
                />
                Danh sách tài liệu
              </h3>
              <span className="bg-gray-700 text-gray-300 px-2 py-0.5 rounded-full text-[10px]">
                {selectedDocs.length}/{uploadedDocs.length}
              </span>
            </div>
            {uploadedDocs.length === 0 ? (
              <p className="text-xs text-gray-500 italic">Chưa có tài liệu nào.</p>
            ) : (
              <ul className="space-y-2">
                {uploadedDocs.map((doc, idx) => (
                  <li key={idx} className="flex items-center gap-2 text-sm text-gray-300 bg-gray-700/30 p-2 rounded-lg border border-gray-700/50 group hover:bg-gray-700/50 transition-colors">
                    <input 
                      type="checkbox" 
                      className="w-3.5 h-3.5 rounded border-gray-600 bg-gray-700 text-blue-500 focus:ring-blue-500 cursor-pointer"
                      checked={selectedDocs.includes(doc)}
                      onChange={() => toggleSelectDoc(doc)}
                    />
                    <span className="truncate flex-1 cursor-pointer select-none" title={doc} onClick={() => toggleSelectDoc(doc)}>{doc}</span>
                  </li>
                ))}
              </ul>
            )}
          </div>
        </div>

        {/* Footer with Status */}
        <div className="mt-auto pt-6 border-t border-gray-700 space-y-3">
            <h3 className="text-xs font-semibold text-gray-500 uppercase tracking-wider">Trạng thái hệ thống</h3>
            <StatusIndicator status={dbStatus.status} message={dbStatus.message} />
            <StatusIndicator status={modelStatus.status} message={modelStatus.message} />
        </div>
      </div>

      {/* Main Chat Area */}
      <div className="flex-1 flex flex-col relative">
        <header className="h-16 border-b border-gray-700 flex items-center px-8 bg-gray-800/50 backdrop-blur-sm sticky top-0 z-10">
          <h1 className="text-lg font-semibold text-gray-200">Hỏi đáp tài liệu thông minh (Gemini Flash)</h1>
        </header>

        <div className="flex-1 overflow-y-auto p-8 space-y-6">
          {messages.map((msg, idx) => (
            <div key={idx} className={`flex items-start gap-4 ${msg.role === 'user' ? 'flex-row-reverse' : ''}`}>
              <div className={`w-10 h-10 rounded-full flex items-center justify-center shrink-0 ${msg.role === 'user' ? 'bg-blue-600' : 'bg-gray-700 border border-gray-600'}`}>
                {msg.role === 'user' ? <User size={20} /> : <Bot size={20} className="text-blue-400" />}
              </div>
              <div className={`max-w-[70%] rounded-2xl p-4 text-sm leading-relaxed shadow-sm ${msg.role === 'user' ? 'bg-blue-700 text-white rounded-tr-none' : 'bg-gray-800 text-gray-200 border border-gray-700 rounded-tl-none'}`}>
                {msg.content}
              </div>
            </div>
          ))}
          {isLoading && (
            <div className="flex items-start gap-4">
              <div className="w-10 h-10 rounded-full bg-gray-700 border border-gray-600 flex items-center justify-center">
                <Bot size={20} className="text-blue-400" />
              </div>
              <div className="bg-gray-800 border border-gray-700 rounded-2xl rounded-tl-none p-4 shadow-sm">
                <Loader2 className="w-5 h-5 text-blue-400 animate-spin" />
              </div>
            </div>
          )}
          <div ref={messagesEndRef} />
        </div>

        <div className="p-8 pt-0 bg-gradient-to-t from-gray-900 via-gray-900 to-transparent">
          <div className="max-w-4xl mx-auto relative group">
            <input type="text" placeholder="Nhập câu hỏi về tài liệu của bạn..." className="w-full bg-gray-800 border border-gray-700 rounded-2xl py-4 pl-6 pr-16 focus:outline-none focus:ring-2 focus:ring-blue-500/50 focus:border-blue-500 transition-all shadow-xl" value={input} onChange={(e) => setInput(e.target.value)} onKeyPress={(e) => e.key === 'Enter' && handleSend()} disabled={isLoading} />
            <button className={`absolute right-3 top-1/2 -translate-y-1/2 w-10 h-10 rounded-xl flex items-center justify-center transition-all ${input.trim() && !isLoading ? 'bg-blue-600 text-white hover:bg-blue-500 shadow-lg shadow-blue-900/20' : 'bg-gray-700 text-gray-500 cursor-not-allowed'}`} onClick={handleSend} disabled={!input.trim() || isLoading}>
              <Send size={18} />
            </button>
          </div>
          <p className="text-center text-xs text-gray-500 mt-4">Ứng dụng RAG sử dụng LangChain và Google Gemini Flash 2.5</p>
        </div>
      </div>
    </div>
  )
}

export default App
