'use client';

import React, { useState } from 'react';
import DashboardLayout from '@/components/layouts/DashboardLayout';
import { 
  Database, 
  TrendingUp, 
  Search, 
  Layers, 
  Plus, 
  Loader2, 
  Globe, 
  CheckCircle,
  BarChart2
} from 'lucide-react';
import { 
  ResponsiveContainer, 
  AreaChart, 
  Area, 
  XAxis, 
  YAxis, 
  CartesianGrid, 
  Tooltip 
} from 'recharts';

interface SEOArticle {
  id: string;
  title: string;
  keyword: string;
  seo_score: number;
  word_count: number;
  published_at: string;
  status: 'PUBLISHED' | 'INDEXED' | 'GENERATING';
}

const seoTrafficData = [
  { date: '25/05', Impressions: 1200, Clicks: 98 },
  { date: '26/05', Impressions: 1450, Clicks: 120 },
  { date: '27/05', Impressions: 1900, Clicks: 154 },
  { date: '28/05', Impressions: 2400, Clicks: 210 },
  { date: '29/05', Impressions: 3100, Clicks: 290 },
  { date: '30/05', Impressions: 4200, Clicks: 412 },
  { date: '31/05', Impressions: 5600, Clicks: 540 },
  { date: '01/06', Impressions: 7200, Clicks: 698 },
];

export default function SEOArbitragePage() {
  const [articles, setArticles] = useState<SEOArticle[]>([
    { id: '1', title: 'Top 10 cách tiết kiệm tiền cho sinh viên năm 2026', keyword: 'tiết kiệm tiền sinh viên', seo_score: 92, word_count: 1420, published_at: '12:30 01/06', status: 'INDEXED' },
    { id: '2', title: 'Đầu tư gì với 5 triệu đồng? Hướng dẫn cho người mới', keyword: 'đầu tư 5 triệu', seo_score: 88, word_count: 1250, published_at: '09:15 31/05', status: 'INDEXED' },
    { id: '3', title: 'So sánh chi tiết các app tích lũy tài chính uy tín nhất', keyword: 'app tích lũy tài chính', seo_score: 95, word_count: 1840, published_at: '16:45 30/05', status: 'PUBLISHED' },
  ]);

  const [keyword, setKeyword] = useState('');
  const [source, setSource] = useState('GOOGLE');
  const [isLoading, setIsLoading] = useState(false);

  const handleCreateArticle = (e: React.FormEvent) => {
    e.preventDefault();
    setIsLoading(true);

    setTimeout(() => {
      const newArticle: SEOArticle = {
        id: Math.random().toString(),
        title: `Phân tích chuyên sâu về từ khóa "${keyword}" - Cập nhật mới nhất`,
        keyword: keyword,
        seo_score: Math.floor(Math.random() * 15) + 81,
        word_count: Math.floor(Math.random() * 600) + 1100,
        published_at: 'Vừa xong',
        status: 'PUBLISHED'
      };

      setArticles((prev) => [newArticle, ...prev]);
      setKeyword('');
      setIsLoading(false);
    }, 2000);
  };

  return (
    <DashboardLayout>
      <div className="space-y-8">
        
        {/* Title */}
        <div>
          <h2 className="text-xl font-semibold text-zinc-100">SEO Arbitrage (Sản xuất Bài viết SEO WordPress)</h2>
          <p className="text-sm text-zinc-400 mt-1">
            Hệ thống tự động crawl nguồn tin tức xu hướng, lên outline chuẩn SEO, gen bài viết dài 1500+ từ bằng LLM và tự động đăng bài lên WordPress.
          </p>
        </div>

        {/* Stats Grid */}
        <div className="grid grid-cols-1 md:grid-cols-4 gap-6">
          <div className="glass p-5 rounded-xl space-y-1">
            <span className="text-[10px] text-zinc-500 uppercase tracking-wider font-semibold">Impressions</span>
            <p className="text-2xl font-bold text-zinc-100">27.3K</p>
            <span className="text-xs text-emerald-400 font-semibold">+32.4% tuần này</span>
          </div>
          <div className="glass p-5 rounded-xl space-y-1">
            <span className="text-[10px] text-zinc-500 uppercase tracking-wider font-semibold">Clicks</span>
            <p className="text-2xl font-bold text-zinc-100">2.5K</p>
            <span className="text-xs text-emerald-400 font-semibold">+24.1% tuần này</span>
          </div>
          <div className="glass p-5 rounded-xl space-y-1">
            <span className="text-[10px] text-zinc-500 uppercase tracking-wider font-semibold">CTR Trung Bình</span>
            <p className="text-2xl font-bold text-zinc-100">9.15%</p>
            <span className="text-xs text-emerald-400 font-semibold">+1.2% từ tháng trước</span>
          </div>
          <div className="glass p-5 rounded-xl space-y-1">
            <span className="text-[10px] text-zinc-500 uppercase tracking-wider font-semibold">Bài viết trên WordPress</span>
            <p className="text-2xl font-bold text-zinc-100">124</p>
            <span className="text-xs text-indigo-400 font-semibold">100% indexed by Google</span>
          </div>
        </div>

        {/* Traffic Chart */}
        <div className="glass p-6 rounded-xl space-y-4">
          <div className="flex items-center gap-2 border-b border-zinc-800 pb-4">
            <BarChart2 className="h-5 w-5 text-emerald-400" />
            <h3 className="text-sm font-semibold text-zinc-200">Lưu lượng truy cập tìm kiếm tự nhiên (Google Search Console)</h3>
          </div>
          <div className="h-64">
            <ResponsiveContainer width="100%" height="100%">
              <AreaChart data={seoTrafficData} margin={{ top: 5, right: 10, left: -20, bottom: 0 }}>
                <defs>
                  <linearGradient id="colorImpressions" x1="0" y1="0" x2="0" y2="1">
                    <stop offset="5%" stopColor="#8b5cf6" stopOpacity={0.2}/>
                    <stop offset="95%" stopColor="#8b5cf6" stopOpacity={0}/>
                  </linearGradient>
                </defs>
                <CartesianGrid strokeDasharray="3 3" stroke="#27272a" vertical={false} />
                <XAxis dataKey="date" stroke="#71717a" fontSize={11} tickLine={false} />
                <YAxis stroke="#71717a" fontSize={11} tickLine={false} axisLine={false} />
                <Tooltip contentStyle={{ backgroundColor: '#18181b', borderColor: '#27272a', borderRadius: '8px' }} />
                <Area type="monotone" dataKey="Impressions" stroke="#8b5cf6" strokeWidth={2} fill="url(#colorImpressions)" />
              </AreaChart>
            </ResponsiveContainer>
          </div>
        </div>

        {/* Split Grid */}
        <div className="grid grid-cols-1 xl:grid-cols-3 gap-8">
          
          {/* Left panel: Trigger Generator */}
          <div className="xl:col-span-1 space-y-6">
            <div className="glass p-6 rounded-xl space-y-6">
              <div className="flex items-center gap-2 border-b border-zinc-800 pb-4">
                <Plus className="h-5 w-5 text-violet-400" />
                <h3 className="text-base font-semibold text-zinc-200">Lên bài từ khóa mới</h3>
              </div>

              <form onSubmit={handleCreateArticle} className="space-y-4">
                <div className="space-y-2">
                  <label className="text-xs font-semibold text-zinc-400 uppercase tracking-wider">Từ khóa đích (Keyword)</label>
                  <input
                    type="text"
                    required
                    value={keyword}
                    onChange={(e) => setKeyword(e.target.value)}
                    placeholder="Ví dụ: cách làm giàu nhanh, đầu tư coin..."
                    className="w-full px-3 py-2.5 rounded-lg bg-zinc-900 border border-zinc-800 text-sm text-zinc-200 placeholder-zinc-500 focus:outline-none focus:border-violet-500"
                  />
                </div>

                <div className="space-y-2">
                  <label className="text-xs font-semibold text-zinc-400 uppercase tracking-wider">Nguồn tham khảo / Trends</label>
                  <select
                    value={source}
                    onChange={(e) => setSource(e.target.value)}
                    className="w-full px-3 py-2.5 rounded-lg bg-zinc-900 border border-zinc-800 text-sm text-zinc-200 focus:outline-none focus:border-violet-500"
                  >
                    <option value="GOOGLE">Google Trends RSS</option>
                    <option value="REDDIT">Reddit Finance hot topics</option>
                    <option value="CUSTOM">Custom Outline (Tự viết kịch bản)</option>
                  </select>
                </div>

                <button
                  type="submit"
                  disabled={isLoading}
                  className="w-full py-3 rounded-lg bg-violet-600 hover:bg-violet-500 font-semibold text-sm text-white flex items-center justify-center gap-2 transition-all glow-primary hover:-translate-y-0.5 cursor-pointer disabled:opacity-50"
                >
                  {isLoading ? (
                    <>
                      <Loader2 className="h-4 w-4 animate-spin" />
                      Đang phân tích & Viết bài...
                    </>
                  ) : (
                    'Tự động Viết & Đăng bài'
                  )}
                </button>
              </form>
            </div>
          </div>

          {/* Right panel: Published List */}
          <div className="xl:col-span-2 space-y-6">
            <div className="glass p-6 rounded-xl space-y-4">
              <div className="border-b border-zinc-800 pb-4">
                <h3 className="text-base font-semibold text-zinc-200">Các bài viết đã xuất bản WordPress</h3>
              </div>

              <div className="overflow-x-auto">
                <table className="w-full text-left border-collapse">
                  <thead>
                    <tr className="border-b border-zinc-800 text-xs font-semibold text-zinc-400 uppercase tracking-wider">
                      <th className="py-3 px-4">Tiêu Đề</th>
                      <th className="py-3 px-4">Từ Khóa</th>
                      <th className="py-3 px-4 text-center">Điểm SEO</th>
                      <th className="py-3 px-4 text-right">Số Từ</th>
                      <th className="py-3 px-4">Trạng Thái</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-zinc-800 text-sm text-zinc-300">
                    {articles.map((art) => (
                      <tr key={art.id} className="hover:bg-zinc-800/20 transition-all">
                        <td className="py-4 px-4 font-medium text-zinc-200 truncate max-w-xs" title={art.title}>
                          {art.title}
                        </td>
                        <td className="py-4 px-4 font-mono text-xs text-zinc-400">{art.keyword}</td>
                        <td className="py-4 px-4 text-center">
                          <span className={`px-2 py-0.5 rounded text-xs font-bold ${
                            art.seo_score >= 90 ? 'bg-emerald-500/10 text-emerald-400' : 'bg-amber-500/10 text-amber-400'
                          }`}>
                            {art.seo_score}/100
                          </span>
                        </td>
                        <td className="py-4 px-4 text-right font-mono">{art.word_count}</td>
                        <td className="py-4 px-4">
                          {art.status === 'INDEXED' ? (
                            <span className="flex items-center gap-1.5 text-xs text-emerald-400 font-semibold">
                              <CheckCircle className="h-3.5 w-3.5" /> Đã Index
                            </span>
                          ) : (
                            <span className="flex items-center gap-1.5 text-xs text-sky-400 font-semibold">
                              <Globe className="h-3.5 w-3.5" /> Đã Đăng WP
                            </span>
                          )}
                        </td>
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
