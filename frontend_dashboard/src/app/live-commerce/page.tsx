'use client';

import React, { useState, useEffect, useRef } from 'react';
import DashboardLayout from '@/components/layouts/DashboardLayout';
import { 
  Tv, 
  MessageSquare, 
  Play, 
  Square, 
  Send, 
  Users, 
  Flame, 
  Bot 
} from 'lucide-react';

interface CommentLog {
  id: string;
  user: string;
  message: string;
  intent: 'Hỏi giá' | 'Hỏi size' | 'Tư vấn' | 'Spam' | 'Khác';
  ai_reply: string;
  timestamp: string;
}

export default function LiveCommercePage() {
  const [isLive, setIsLive] = useState(false);
  const [comments, setComments] = useState<CommentLog[]>([]);
  const [viewerCount, setViewerCount] = useState(0);
  const [revenue, setRevenue] = useState(0);
  
  // Custom chat message input
  const [inputMessage, setInputMessage] = useState('');
  const chatEndRef = useRef<HTMLDivElement>(null);

  // Mock list of usernames & messages for live simulation
  const mockUsers = ['Minh Thư', 'Quốc Bảo', 'Hải Nam', 'Ngọc Ánh', 'Hoàng Huy', 'Thu Thảo', 'Phương Nam'];
  const mockQuestions = [
    { message: 'Sản phẩm này bao nhiêu tiền vậy shop ơi?', intent: 'Hỏi giá' as const, reply: 'Sản phẩm bên mình đang ưu đãi giảm 20% còn 299K nha bạn!' },
    { message: 'Có size L cho người 75kg không ạ?', intent: 'Hỏi size' as const, reply: 'Có nha bạn ơi, người 75kg mặc size L vừa in, form thoải mái lắm.' },
    { message: 'Chất liệu vải gì vậy shop?', intent: 'Tư vấn' as const, reply: 'Chất liệu Cotton 100% sợi tự nhiên co giãn 4 chiều mềm mát ạ.' },
    { message: 'Mẫu mặc màu gì thế?', intent: 'Tư vấn' as const, reply: 'Mẫu đang mặc là màu Xám Khói cực kỳ tôn da nha.' },
    { message: 'Shop lừa đảo à?', intent: 'Spam' as const, reply: 'Chào bạn, sản phẩm bên mình bảo hành 1 đổi 1 trong 7 ngày, bạn yên tâm nhé!' },
  ];

  // Auto-scroll chat to bottom
  useEffect(() => {
    chatEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [comments]);

  // Simulate live WebSocket stream when isLive is True
  useEffect(() => {
    if (!isLive) {
      setViewerCount(0);
      return;
    }

    setViewerCount(142);
    
    const interval = setInterval(() => {
      // Pick random user and query
      const user = mockUsers[Math.floor(Math.random() * mockUsers.length)];
      const qIndex = Math.floor(Math.random() * mockQuestions.length);
      const question = mockQuestions[qIndex];

      const newLog: CommentLog = {
        id: Math.random().toString(),
        user,
        message: question.message,
        intent: question.intent,
        ai_reply: question.reply,
        timestamp: new Date().toLocaleTimeString('vi-VN', { hour: '2-digit', minute: '2-digit', second: '2-digit' }),
      };

      setComments((prev) => [...prev, newLog]);
      setViewerCount((prev) => prev + Math.floor(Math.random() * 5) - 2);
      
      if (question.intent === 'Hỏi giá' || question.intent === 'Hỏi size') {
        setRevenue((prev) => prev + Math.floor(Math.random() * 300) + 150);
      }
    }, 4000);

    return () => clearInterval(interval);
  }, [isLive]);

  const handleSend = (e: React.FormEvent) => {
    e.preventDefault();
    if (!inputMessage.trim() || !isLive) return;

    const userMessage = inputMessage.trim();
    setInputMessage('');

    // Add manual message
    const newLog: CommentLog = {
      id: Math.random().toString(),
      user: 'Khách hàng (Bạn)',
      message: userMessage,
      intent: 'Tư vấn',
      ai_reply: 'Virtual MC đang tiếp nhận câu hỏi của bạn và trả lời trong vài giây...',
      timestamp: new Date().toLocaleTimeString('vi-VN', { hour: '2-digit', minute: '2-digit', second: '2-digit' }),
    };

    setComments((prev) => [...prev, newLog]);

    // Simulate AI response after 2 seconds
    setTimeout(() => {
      setComments((prev) => prev.map((item) => {
        if (item.id === newLog.id) {
          return {
            ...item,
            ai_reply: 'Dạ sản phẩm này bên mình còn đủ hàng và sẵn sàng giao hàng ngay trong hôm nay ạ!'
          };
        }
        return item;
      }));
    }, 2000);
  };

  const getIntentColor = (intent: CommentLog['intent']) => {
    switch (intent) {
      case 'Hỏi giá':
        return 'bg-emerald-500/10 text-emerald-400 border-emerald-500/20';
      case 'Hỏi size':
        return 'bg-blue-500/10 text-blue-400 border-blue-500/20';
      case 'Spam':
        return 'bg-red-500/10 text-red-400 border-red-500/20';
      default:
        return 'bg-zinc-800 text-zinc-400 border-zinc-700';
    }
  };

  return (
    <DashboardLayout>
      <div className="space-y-6">
        
        {/* Top bar control stats */}
        <div className="glass p-6 rounded-xl flex flex-wrap items-center justify-between gap-6">
          <div className="flex items-center gap-4">
            <button
              onClick={() => {
                setIsLive(!isLive);
                if (isLive) setComments([]);
              }}
              className={`px-5 py-3 rounded-lg font-semibold text-sm flex items-center gap-2 cursor-pointer transition-all ${
                isLive 
                  ? 'bg-red-600 hover:bg-red-500 text-white glow-orange' 
                  : 'bg-violet-600 hover:bg-violet-500 text-white glow-primary'
              }`}
            >
              {isLive ? (
                <>
                  <Square className="h-4 w-4 fill-white" /> Dừng Livestream
                </>
              ) : (
                <>
                  <Play className="h-4 w-4 fill-white" /> Bắt đầu Livestream
                </>
              )}
            </button>

            <div className="flex items-center gap-2 text-zinc-400 text-sm">
              <span className={`h-2.5 w-2.5 rounded-full ${isLive ? 'bg-red-500 animate-pulse' : 'bg-zinc-600'}`}></span>
              <span>{isLive ? 'Đang Live' : 'Ngoại tuyến (Offline)'}</span>
            </div>
          </div>

          <div className="flex items-center gap-8">
            <div className="flex items-center gap-2">
              <Users className="h-4.5 w-4.5 text-sky-400" />
              <span className="text-zinc-400 text-xs uppercase font-semibold">Người xem:</span>
              <span className="text-sm font-bold text-zinc-100">{viewerCount}</span>
            </div>
            <div className="flex items-center gap-2">
              <Flame className="h-4.5 w-4.5 text-amber-500" />
              <span className="text-zinc-400 text-xs uppercase font-semibold">Doanh thu ước tính:</span>
              <span className="text-sm font-bold text-zinc-100">{revenue}k VNĐ</span>
            </div>
          </div>
        </div>

        {/* Split View Grid */}
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
          
          {/* Left Panel: Virtual MC Player Simulation */}
          <div className="glass rounded-xl overflow-hidden flex flex-col justify-between min-h-[500px]">
            <div className="h-12 border-b border-zinc-800 flex items-center px-6 gap-2">
              <Tv className="h-4.5 w-4.5 text-violet-400" />
              <span className="text-sm font-semibold text-zinc-200">Khung Phát MC Ảo</span>
            </div>
            
            <div className="flex-1 bg-zinc-950 flex flex-col items-center justify-center relative">
              {isLive ? (
                <>
                  {/* Virtual MC Simulation Video Display */}
                  <div className="absolute inset-0 bg-[radial-gradient(ellipse_at_center,_var(--tw-gradient-stops))] from-violet-950/20 via-zinc-950 to-zinc-950"></div>
                  
                  {/* Avatar simulation */}
                  <div className="relative z-10 flex flex-col items-center gap-4">
                    <div className="h-32 w-32 rounded-full border-2 border-violet-500 bg-zinc-900 flex items-center justify-center glow-primary overflow-hidden">
                      <div className="h-28 w-28 rounded-full bg-violet-600/20 flex items-center justify-center">
                        <Bot className="h-16 w-16 text-violet-400 animate-bounce" />
                      </div>
                    </div>
                    <span className="text-sm font-medium text-violet-300">Virtual MC: Agent AI (V2)</span>
                    <span className="text-xs text-zinc-500 px-3 py-1 bg-zinc-900 border border-zinc-800 rounded-full">
                      Đang phân tích khung hình & kịch bản...
                    </span>
                  </div>

                  {/* Audio wave simulation */}
                  <div className="absolute bottom-6 left-0 right-0 flex items-center justify-center gap-1">
                    {[...Array(8)].map((_, i) => (
                      <span key={i} className="h-4 w-1 bg-violet-500 rounded-full animate-[pulse_1s_infinite]" style={{ animationDelay: `${i * 0.1}s` }}></span>
                    ))}
                  </div>
                </>
              ) : (
                <div className="text-zinc-500 text-sm flex flex-col items-center gap-3">
                  <Tv className="h-12 w-12 text-zinc-700" />
                  Chưa bắt đầu phiên phát. Nhấn nút bắt đầu để livestream.
                </div>
              )}
            </div>
          </div>

          {/* Right Panel: WebSocket Live Chat & AI Replies */}
          <div className="glass rounded-xl overflow-hidden flex flex-col h-[500px]">
            <div className="h-12 border-b border-zinc-800 flex items-center px-6 gap-2">
              <MessageSquare className="h-4.5 w-4.5 text-sky-400" />
              <span className="text-sm font-semibold text-zinc-200">Luồng Tin Nhắn (WebSocket Live)</span>
            </div>

            {/* Chat List */}
            <div className="flex-1 overflow-y-auto p-6 space-y-4">
              {comments.map((log) => (
                <div key={log.id} className="space-y-2 p-3 rounded-lg bg-zinc-900/60 border border-zinc-800">
                  <div className="flex items-center justify-between">
                    <span className="text-xs font-bold text-violet-300">{log.user}</span>
                    <div className="flex items-center gap-2">
                      <span className={`text-[10px] px-2 py-0.5 rounded border font-semibold ${getIntentColor(log.intent)}`}>
                        {log.intent}
                      </span>
                      <span className="text-[10px] text-zinc-500">{log.timestamp}</span>
                    </div>
                  </div>
                  <p className="text-sm text-zinc-200">{log.message}</p>
                  
                  {/* AI response arrow */}
                  <div className="border-t border-zinc-800/80 pt-2 mt-2 flex gap-2 items-start">
                    <span className="text-[10px] uppercase font-bold text-sky-400 mt-0.5">AI MC:</span>
                    <p className="text-xs text-zinc-400 flex-1 italic">{log.ai_reply}</p>
                  </div>
                </div>
              ))}

              {comments.length === 0 && (
                <div className="h-full flex items-center justify-center text-zinc-500 text-sm">
                  {isLive ? 'Đang đợi khách hàng nhắn tin...' : 'Chưa kết nối WebSocket.'}
                </div>
              )}
              <div ref={chatEndRef} />
            </div>

            {/* Input form */}
            <form onSubmit={handleSend} className="p-4 border-t border-zinc-800 bg-[#09090b]/80 flex gap-3">
              <input
                type="text"
                disabled={!isLive}
                value={inputMessage}
                onChange={(e) => setInputMessage(e.target.value)}
                placeholder={isLive ? "Nhập câu hỏi giả lập..." : "Hãy bắt đầu live trước khi gõ..."}
                className="flex-1 px-4 py-2.5 rounded-lg bg-zinc-900 border border-zinc-800 text-sm text-zinc-200 focus:outline-none focus:border-violet-500 disabled:opacity-50"
              />
              <button
                type="submit"
                disabled={!isLive}
                className="px-4 py-2.5 rounded-lg bg-violet-600 hover:bg-violet-500 text-white transition-all cursor-pointer disabled:opacity-50 disabled:pointer-events-none"
              >
                <Send className="h-4.5 w-4.5" />
              </button>
            </form>

          </div>
        </div>
      </div>
    </DashboardLayout>
  );
}
