'use client';

import React, { useState } from 'react';
import DashboardLayout from '@/components/layouts/DashboardLayout';
import { 
  Mail, 
  Send, 
  Users, 
  MessageSquare, 
  TrendingUp, 
  Plus, 
  CheckCircle,
  Clock,
  Loader2
} from 'lucide-react';

interface Campaign {
  id: string;
  name: string;
  platform: 'REDDIT' | 'EMAIL' | 'TWITTER';
  status: 'ACTIVE' | 'PAUSED' | 'COMPLETED';
  sent_count: number;
  replies_count: number;
  conversion_rate: string;
}

export default function OutreachPage() {
  const [campaigns, setCampaigns] = useState<Campaign[]>([
    { id: '1', name: 'Reddit Finance Subreddits Warmup', platform: 'REDDIT', status: 'ACTIVE', sent_count: 142, replies_count: 28, conversion_rate: '19.7%' },
    { id: '2', name: 'KOL Partnership Cold Email v1', platform: 'EMAIL', status: 'ACTIVE', sent_count: 85, replies_count: 12, conversion_rate: '14.1%' },
    { id: '3', name: 'Twitter Growth Hacking Automation', platform: 'TWITTER', status: 'PAUSED', sent_count: 420, replies_count: 65, conversion_rate: '15.4%' },
  ]);

  const [name, setName] = useState('');
  const [platform, setPlatform] = useState<'REDDIT' | 'EMAIL' | 'TWITTER'>('REDDIT');
  const [keyword, setKeyword] = useState('');
  const [isLoading, setIsLoading] = useState(false);

  const handleCreateCampaign = (e: React.FormEvent) => {
    e.preventDefault();
    setIsLoading(true);

    setTimeout(() => {
      const newCamp: Campaign = {
        id: Math.random().toString(),
        name: name,
        platform: platform,
        status: 'ACTIVE',
        sent_count: 0,
        replies_count: 0,
        conversion_rate: '0%'
      };

      setCampaigns((prev) => [newCamp, ...prev]);
      setName('');
      setKeyword('');
      setIsLoading(false);
    }, 1500);
  };

  const getPlatformBadge = (plat: Campaign['platform']) => {
    switch (plat) {
      case 'REDDIT':
        return <span className="px-2.5 py-0.5 rounded text-xs font-semibold bg-orange-500/10 text-orange-400 border border-orange-500/20">Reddit</span>;
      case 'EMAIL':
        return <span className="px-2.5 py-0.5 rounded text-xs font-semibold bg-sky-500/10 text-sky-400 border border-sky-500/20">Email</span>;
      case 'TWITTER':
        return <span className="px-2.5 py-0.5 rounded text-xs font-semibold bg-violet-500/10 text-violet-400 border border-violet-500/20">Twitter</span>;
    }
  };

  return (
    <DashboardLayout>
      <div className="space-y-8">
        
        {/* Header Title */}
        <div>
          <h2 className="text-xl font-semibold text-zinc-100">Outreach Campaigns (Tiếp cận tự động)</h2>
          <p className="text-sm text-zinc-400 mt-1">
            Thiết lập các Agent chuyên đi rải comment, gửi tin nhắn tự động tìm kiếm tệp khách hàng tiềm năng trên Reddit, Twitter và Email.
          </p>
        </div>

        {/* Stats Grid */}
        <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
          <div className="glass p-6 rounded-xl flex items-center justify-between">
            <div className="space-y-1">
              <span className="text-xs text-zinc-400 uppercase tracking-wider font-semibold">Đã Tiếp Cận</span>
              <p className="text-2xl font-bold text-zinc-100">647</p>
            </div>
            <Send className="h-6 w-6 text-sky-400" />
          </div>
          <div className="glass p-6 rounded-xl flex items-center justify-between">
            <div className="space-y-1">
              <span className="text-xs text-zinc-400 uppercase tracking-wider font-semibold">Lượt Phản Hồi</span>
              <p className="text-2xl font-bold text-zinc-100">105</p>
            </div>
            <MessageSquare className="h-6 w-6 text-emerald-400" />
          </div>
          <div className="glass p-6 rounded-xl flex items-center justify-between">
            <div className="space-y-1">
              <span className="text-xs text-zinc-400 uppercase tracking-wider font-semibold">Tỷ lệ Chuyển Đổi</span>
              <p className="text-2xl font-bold text-zinc-100">16.2%</p>
            </div>
            <TrendingUp className="h-6 w-6 text-violet-400" />
          </div>
        </div>

        {/* Split Section */}
        <div className="grid grid-cols-1 xl:grid-cols-3 gap-8">
          
          {/* Create Campaign Form */}
          <div className="xl:col-span-1 space-y-6">
            <div className="glass p-6 rounded-xl space-y-6">
              <div className="flex items-center gap-2 border-b border-zinc-800 pb-4">
                <Plus className="h-5 w-5 text-violet-400" />
                <h3 className="text-base font-semibold text-zinc-200">Tạo Chiến Dịch Mới</h3>
              </div>

              <form onSubmit={handleCreateCampaign} className="space-y-4">
                <div className="space-y-2">
                  <label className="text-xs font-semibold text-zinc-400 uppercase tracking-wider">Tên chiến dịch</label>
                  <input
                    type="text"
                    required
                    value={name}
                    onChange={(e) => setName(e.target.value)}
                    placeholder="Ví dụ: Reddit r/marketing lead gen..."
                    className="w-full px-3 py-2.5 rounded-lg bg-zinc-900 border border-zinc-800 text-sm text-zinc-200 placeholder-zinc-500 focus:outline-none focus:border-violet-500"
                  />
                </div>

                <div className="space-y-2">
                  <label className="text-xs font-semibold text-zinc-400 uppercase tracking-wider">Nền tảng</label>
                  <select
                    value={platform}
                    onChange={(e) => setPlatform(e.target.value as any)}
                    className="w-full px-3 py-2.5 rounded-lg bg-zinc-900 border border-zinc-800 text-sm text-zinc-200 focus:outline-none focus:border-violet-500"
                  >
                    <option value="REDDIT">Reddit (Auto Comments & DMs)</option>
                    <option value="EMAIL">Cold Email Automation</option>
                    <option value="TWITTER">Twitter Mention Outreach</option>
                  </select>
                </div>

                <div className="space-y-2">
                  <label className="text-xs font-semibold text-zinc-400 uppercase tracking-wider">Từ khóa / Tag target</label>
                  <input
                    type="text"
                    required
                    value={keyword}
                    onChange={(e) => setKeyword(e.target.value)}
                    placeholder="Ví dụ: save money, make video, kol"
                    className="w-full px-3 py-2.5 rounded-lg bg-zinc-900 border border-zinc-800 text-sm text-zinc-200 placeholder-zinc-500 focus:outline-none focus:border-violet-500"
                  />
                </div>

                <button
                  type="submit"
                  disabled={isLoading}
                  className="w-full py-3 rounded-lg bg-violet-600 hover:bg-violet-500 font-semibold text-sm text-white flex items-center justify-center gap-2 transition-all glow-primary hover:-translate-y-0.5 cursor-pointer disabled:opacity-50"
                >
                  {isLoading ? (
                    <>
                      <Loader2 className="h-4 w-4 animate-spin" />
                      Đang kích hoạt Agent...
                    </>
                  ) : (
                    'Kích Hoạt Agent'
                  )}
                </button>
              </form>
            </div>
          </div>

          {/* Campaigns List */}
          <div className="xl:col-span-2 space-y-6">
            <div className="glass p-6 rounded-xl space-y-4">
              <div className="border-b border-zinc-800 pb-4">
                <h3 className="text-base font-semibold text-zinc-200">Trạng thái các Agent Outreach</h3>
              </div>

              <div className="overflow-x-auto">
                <table className="w-full text-left border-collapse">
                  <thead>
                    <tr className="border-b border-zinc-800 text-xs font-semibold text-zinc-400 uppercase tracking-wider">
                      <th className="py-3 px-4">Tên Chiến Dịch</th>
                      <th className="py-3 px-4">Nền Tảng</th>
                      <th className="py-3 px-4">Trạng Thái</th>
                      <th className="py-3 px-4 text-right">Đã Gửi</th>
                      <th className="py-3 px-4 text-right">Phản Hồi</th>
                      <th className="py-3 px-4 text-right">Chuyển Đổi</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-zinc-800 text-sm text-zinc-300">
                    {campaigns.map((camp) => (
                      <tr key={camp.id} className="hover:bg-zinc-800/20 transition-all">
                        <td className="py-4 px-4 font-medium text-zinc-200">{camp.name}</td>
                        <td className="py-4 px-4">{getPlatformBadge(camp.platform)}</td>
                        <td className="py-4 px-4">
                          {camp.status === 'ACTIVE' ? (
                            <span className="flex items-center gap-1 text-xs text-emerald-400 font-medium">
                              <CheckCircle className="h-3 w-3" /> Đang Chạy
                            </span>
                          ) : (
                            <span className="flex items-center gap-1 text-xs text-zinc-500 font-medium">
                              <Clock className="h-3 w-3" /> Tạm Dừng
                            </span>
                          )}
                        </td>
                        <td className="py-4 px-4 text-right font-mono">{camp.sent_count}</td>
                        <td className="py-4 px-4 text-right font-mono text-emerald-400">{camp.replies_count}</td>
                        <td className="py-4 px-4 text-right font-semibold text-violet-400">{camp.conversion_rate}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </div>
          </div>
        </div>

      </div>
    </DashboardLayout>
  );
}
