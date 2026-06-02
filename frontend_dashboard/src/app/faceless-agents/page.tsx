'use client';

import React, { useState, useEffect } from 'react';
import DashboardLayout from '@/components/layouts/DashboardLayout';
import { api } from '@/lib/api';
import { 
  Video, 
  Plus, 
  Loader2, 
  CheckCircle2, 
  XCircle, 
  Clock, 
  HelpCircle,
  Play
} from 'lucide-react';

interface ContentItem {
  id: string;
  title: string;
  status: 'DRAFT' | 'PENDING' | 'PROCESSING' | 'READY' | 'SCHEDULED' | 'PUBLISHED' | 'FAILED';
  channel_id: string;
  created_at: string;
  updated_at: string;
}

export default function FacelessAgentsPage() {
  const [channels, setChannels] = useState<any[]>([]);
  const [selectedChannel, setSelectedChannel] = useState('');
  const [topic, setTopic] = useState('');
  const [style, setStyle] = useState('modern');
  const [duration, setDuration] = useState(60);
  const [isLoading, setIsLoading] = useState(false);
  const [message, setMessage] = useState('');
  const [isError, setIsError] = useState(false);

  // Content items table state
  const [contentItems, setContentItems] = useState<ContentItem[]>([]);
  const [isTableLoading, setIsTableLoading] = useState(false);

  // Fetch Channels
  useEffect(() => {
    api.get('/channels/')
      .then((res) => {
        setChannels(res.data);
        if (res.data.length > 0) {
          setSelectedChannel(res.data[0].id);
        }
      })
      .catch((err) => console.error('Lỗi fetch channels:', err));
  }, []);

  // Fetch Content Items
  const fetchContent = () => {
    setIsTableLoading(true);
    api.get('/content/')
      .then((res) => {
        setContentItems(res.data);
      })
      .catch((err) => console.error('Lỗi fetch content:', err))
      .finally(() => setIsTableLoading(false));
  };

  useEffect(() => {
    fetchContent();
    
    // Auto-poll status every 5 seconds
    const interval = setInterval(fetchContent, 5000);
    return () => clearInterval(interval);
  }, []);

  // Trigger Content Pipeline Task
  const handleGenerate = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!selectedChannel) {
      setMessage('Vui lòng chọn hoặc tạo kênh trước');
      setIsError(true);
      return;
    }
    
    setIsLoading(true);
    setMessage('');
    setIsError(false);

    try {
      const payload = {
        channel_id: selectedChannel,
        topic: topic,
        style: style,
        duration_seconds: duration,
        platform: 'YOUTUBE',
        extra_instructions: ''
      };

      const response = await api.post('/content/generate', payload);
      setMessage(response.data.message || 'Pipeline bắt đầu. Đang xử lý video ngầm.');
      setTopic('');
      fetchContent();
    } catch (err: any) {
      setMessage(err.response?.data?.detail || 'Lỗi trigger content pipeline');
      setIsError(true);
    } finally {
      setIsLoading(false);
    }
  };

  const getStatusBadge = (status: ContentItem['status']) => {
    switch (status) {
      case 'PUBLISHED':
        return (
          <span className="flex items-center gap-1.5 px-2.5 py-1 rounded-full text-xs font-semibold bg-emerald-500/10 text-emerald-400 border border-emerald-500/20 glow-green">
            <CheckCircle2 className="h-3 w-3" /> Đã Đăng
          </span>
        );
      case 'PROCESSING':
        return (
          <span className="flex items-center gap-1.5 px-2.5 py-1 rounded-full text-xs font-semibold bg-violet-500/10 text-violet-400 border border-violet-500/20">
            <Loader2 className="h-3 w-3 animate-spin" /> Đang Render
          </span>
        );
      case 'PENDING':
        return (
          <span className="flex items-center gap-1.5 px-2.5 py-1 rounded-full text-xs font-semibold bg-sky-500/10 text-sky-400 border border-sky-500/20">
            <Clock className="h-3 w-3" /> Chờ Worker
          </span>
        );
      case 'FAILED':
        return (
          <span className="flex items-center gap-1.5 px-2.5 py-1 rounded-full text-xs font-semibold bg-red-500/10 text-red-400 border border-red-500/20">
            <XCircle className="h-3 w-3" /> Thất Bại
          </span>
        );
      default:
        return (
          <span className="flex items-center gap-1.5 px-2.5 py-1 rounded-full text-xs font-semibold bg-zinc-800 text-zinc-400 border border-zinc-700">
            <HelpCircle className="h-3 w-3" /> {status}
          </span>
        );
    }
  };

  return (
    <DashboardLayout>
      <div className="grid grid-cols-1 xl:grid-cols-3 gap-8">
        
        {/* Left Side: Create Video Task */}
        <div className="xl:col-span-1 space-y-6">
          <div className="glass p-6 rounded-xl space-y-6">
            <div className="flex items-center gap-2 border-b border-zinc-800 pb-4">
              <Plus className="h-5 w-5 text-violet-400" />
              <h3 className="text-base font-semibold text-zinc-200">Sản xuất Video mới</h3>
            </div>

            {message && (
              <div className={`p-3 rounded-lg border text-xs text-center ${
                isError 
                  ? 'border-red-500/20 bg-red-500/5 text-red-400' 
                  : 'border-emerald-500/20 bg-emerald-500/5 text-emerald-400'
              }`}>
                {message}
              </div>
            )}

            <form onSubmit={handleGenerate} className="space-y-4">
              {/* Select Channel */}
              <div className="space-y-2">
                <label className="text-xs font-semibold text-zinc-400 uppercase tracking-wider">Chọn Kênh</label>
                <select
                  required
                  value={selectedChannel}
                  onChange={(e) => setSelectedChannel(e.target.value)}
                  className="w-full px-3 py-2.5 rounded-lg bg-zinc-900 border border-zinc-800 text-sm text-zinc-200 focus:outline-none focus:border-violet-500"
                >
                  {channels.map((chan) => (
                    <option key={chan.id} value={chan.id}>
                      {chan.name} ({chan.niche})
                    </option>
                  ))}
                  {channels.length === 0 && (
                    <option value="">Không tìm thấy kênh nào</option>
                  )}
                </select>
              </div>

              {/* Topic Input */}
              <div className="space-y-2">
                <label className="text-xs font-semibold text-zinc-400 uppercase tracking-wider">Chủ đề video (Topic)</label>
                <input
                  type="text"
                  required
                  value={topic}
                  onChange={(e) => setTopic(e.target.value)}
                  placeholder="Ví dụ: Làm thế nào để tiết kiệm 10 triệu..."
                  className="w-full px-3 py-2.5 rounded-lg bg-zinc-900 border border-zinc-800 text-sm text-zinc-200 placeholder-zinc-500 focus:outline-none focus:border-violet-500"
                />
              </div>

              {/* Duration / Style Grid */}
              <div className="grid grid-cols-2 gap-4">
                <div className="space-y-2">
                  <label className="text-xs font-semibold text-zinc-400 uppercase tracking-wider">Phong cách</label>
                  <select
                    value={style}
                    onChange={(e) => setStyle(e.target.value)}
                    className="w-full px-3 py-2.5 rounded-lg bg-zinc-900 border border-zinc-800 text-sm text-zinc-200 focus:outline-none focus:border-violet-500"
                  >
                    <option value="modern">Hiện đại</option>
                    <option value="anime">Anime</option>
                    <option value="cinematic">Điện ảnh</option>
                    <option value="cyberpunk">Cyberpunk</option>
                  </select>
                </div>
                <div className="space-y-2">
                  <label className="text-xs font-semibold text-zinc-400 uppercase tracking-wider">Thời lượng</label>
                  <select
                    value={duration}
                    onChange={(e) => setDuration(Number(e.target.value))}
                    className="w-full px-3 py-2.5 rounded-lg bg-zinc-900 border border-zinc-800 text-sm text-zinc-200 focus:outline-none focus:border-violet-500"
                  >
                    <option value={30}>30 giây</option>
                    <option value={60}>60 giây (Shorts)</option>
                    <option value={120}>2 phút</option>
                  </select>
                </div>
              </div>

              {/* Trigger Submit */}
              <button
                type="submit"
                disabled={isLoading}
                className="w-full py-3 rounded-lg bg-violet-600 hover:bg-violet-500 font-semibold text-sm text-white flex items-center justify-center gap-2 transition-all glow-primary hover:-translate-y-0.5 cursor-pointer disabled:opacity-50"
              >
                {isLoading ? (
                  <>
                    <Loader2 className="h-4 w-4 animate-spin" />
                    Đang kích hoạt...
                  </>
                ) : (
                  <>
                    <Play className="h-4 w-4 fill-white" />
                    Kích hoạt Pipeline
                  </>
                )}
              </button>
            </form>
          </div>
        </div>

        {/* Right Side: Process Queue & History */}
        <div className="xl:col-span-2 space-y-6">
          <div className="glass p-6 rounded-xl space-y-4">
            <div className="flex items-center justify-between border-b border-zinc-800 pb-4">
              <div className="flex items-center gap-2">
                <Video className="h-5 w-5 text-sky-400" />
                <h3 className="text-base font-semibold text-zinc-200">Danh sách Videos & Lịch trình xử lý</h3>
              </div>
              <button 
                onClick={fetchContent}
                className="text-xs text-violet-400 hover:text-violet-300 font-medium cursor-pointer"
              >
                Tải lại
              </button>
            </div>

            {/* Table layout */}
            <div className="overflow-x-auto">
              {isTableLoading && contentItems.length === 0 ? (
                <div className="flex items-center justify-center py-12 text-zinc-500 gap-2">
                  <Loader2 className="h-5 w-5 animate-spin text-violet-500" />
                  Đang tải danh sách...
                </div>
              ) : (
                <table className="w-full text-left border-collapse">
                  <thead>
                    <tr className="border-b border-zinc-800 text-xs font-semibold text-zinc-400 uppercase tracking-wider">
                      <th className="py-3 px-4">Chủ Đề (Topic)</th>
                      <th className="py-3 px-4">Trạng Thái</th>
                      <th className="py-3 px-4">Ngày Tạo</th>
                      <th className="py-3 px-4">Độ Tiến Trình (Celery Pipeline)</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-zinc-800 text-sm text-zinc-300">
                    {contentItems.map((item) => (
                      <tr key={item.id} className="hover:bg-zinc-800/20 transition-all">
                        <td className="py-4 px-4 font-medium text-zinc-200">{item.title}</td>
                        <td className="py-4 px-4">{getStatusBadge(item.status)}</td>
                        <td className="py-4 px-4 text-xs text-zinc-500">
                          {new Date(item.created_at).toLocaleTimeString('vi-VN')} {new Date(item.created_at).toLocaleDateString('vi-VN')}
                        </td>
                        <td className="py-4 px-4 w-48">
                          {item.status === 'PROCESSING' ? (
                            <div className="space-y-1">
                              <div className="w-full bg-zinc-800 rounded-full h-1.5 overflow-hidden">
                                <div className="bg-violet-500 h-full rounded-full animate-[shimmer_2s_infinite]" style={{ width: '45%' }}></div>
                              </div>
                              <span className="text-[10px] text-zinc-500 block">Render Voice (45%)</span>
                            </div>
                          ) : item.status === 'PUBLISHED' ? (
                            <div className="space-y-1">
                              <div className="w-full bg-zinc-800 rounded-full h-1.5 overflow-hidden">
                                <div className="bg-emerald-500 h-full rounded-full" style={{ width: '100%' }}></div>
                              </div>
                              <span className="text-[10px] text-emerald-500 block">Hoàn thành (100%)</span>
                            </div>
                          ) : item.status === 'FAILED' ? (
                            <div className="space-y-1">
                              <div className="w-full bg-zinc-800 rounded-full h-1.5 overflow-hidden">
                                <div className="bg-red-500 h-full rounded-full" style={{ width: '15%' }}></div>
                              </div>
                              <span className="text-[10px] text-red-400 block">Lỗi API / Lịch sử lỗi</span>
                            </div>
                          ) : (
                            <span className="text-xs text-zinc-600">N/A</span>
                          )}
                        </td>
                      </tr>
                    ))}
                    {contentItems.length === 0 && (
                      <tr>
                        <td colSpan={4} className="py-8 text-center text-zinc-500 text-sm">
                          Chưa có video nào được kích hoạt sản xuất.
                        </td>
                      </tr>
                    )}
                  </tbody>
                </table>
              )}
            </div>
          </div>
        </div>
      </div>
    </DashboardLayout>
  );
}
