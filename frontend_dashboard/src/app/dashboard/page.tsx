'use client';

import React from 'react';
import DashboardLayout from '@/components/layouts/DashboardLayout';
import { 
  TrendingUp, 
  DollarSign, 
  Video, 
  Eye, 
  CheckCircle,
  AlertTriangle,
  Cpu
} from 'lucide-react';
import { 
  AreaChart, 
  Area, 
  XAxis, 
  YAxis, 
  CartesianGrid, 
  Tooltip, 
  ResponsiveContainer,
  BarChart,
  Bar,
  Legend
} from 'recharts';

// Mock data for analytics
const apiCostData = [
  { date: '25/05', Gemini: 0.12, OpenAI: 0.45 },
  { date: '26/05', Gemini: 0.18, OpenAI: 0.52 },
  { date: '27/05', Gemini: 0.32, OpenAI: 0.38 },
  { date: '28/05', Gemini: 0.28, OpenAI: 0.42 },
  { date: '29/05', Gemini: 0.45, OpenAI: 0.15 },
  { date: '30/05', Gemini: 0.62, OpenAI: 0.08 },
  { date: '31/05', Gemini: 0.55, OpenAI: 0.12 },
  { date: '01/06', Gemini: 0.78, OpenAI: 0.02 },
];

const trafficData = [
  { date: '25/05', TikTok: 4200, YouTube: 2800 },
  { date: '26/05', TikTok: 5100, YouTube: 3400 },
  { date: '27/05', TikTok: 4900, YouTube: 4100 },
  { date: '28/05', TikTok: 6200, YouTube: 3900 },
  { date: '29/05', TikTok: 7800, YouTube: 5600 },
  { date: '30/05', TikTok: 9100, YouTube: 6800 },
  { date: '31/05', TikTok: 8700, YouTube: 7200 },
  { date: '01/06', TikTok: 12500, YouTube: 9800 },
];

export default function DashboardPage() {
  const stats = [
    { name: 'Tổng Chi Phí API', value: '$2.98', change: '+12.4%', icon: DollarSign, color: 'text-violet-400', bg: 'bg-violet-500/5' },
    { name: 'Videos Đã Sản Xuất', value: '48', change: '+8 videos', icon: Video, color: 'text-sky-400', bg: 'bg-sky-500/5' },
    { name: 'Lượt Xem Tích Lũy', value: '74.2K', change: '+24.1%', icon: Eye, color: 'text-emerald-400', bg: 'bg-emerald-500/5' },
    { name: 'Tỷ Lệ Đăng Bài', value: '96.2%', change: '+1.8%', icon: CheckCircle, color: 'text-amber-400', bg: 'bg-amber-500/5' },
  ];

  return (
    <DashboardLayout>
      <div className="space-y-8">
        {/* Welcome Section */}
        <div>
          <h2 className="text-xl font-semibold text-zinc-100">Tổng quan hệ thống</h2>
          <p className="text-sm text-zinc-400 mt-1">
            Chào mừng bạn quay lại. Dưới đây là trạng thái hoạt động tổng quát của các Agent và chi phí vận hành.
          </p>
        </div>

        {/* Stats Grid */}
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
          {stats.map((stat, i) => {
            const Icon = stat.icon;
            return (
              <div key={i} className="glass p-6 rounded-xl flex items-center justify-between">
                <div className="space-y-2">
                  <p className="text-xs font-medium text-zinc-400 uppercase tracking-wider">{stat.name}</p>
                  <div className="flex items-baseline gap-2">
                    <span className="text-2xl font-bold text-zinc-100">{stat.value}</span>
                    <span className="text-xs font-semibold text-emerald-400">{stat.change}</span>
                  </div>
                </div>
                <div className={`h-11 w-11 rounded-lg ${stat.bg} flex items-center justify-center border border-white/5`}>
                  <Icon className={`h-5 w-5 ${stat.color}`} />
                </div>
              </div>
            );
          })}
        </div>

        {/* Charts Grid */}
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
          {/* Chart 1: API Cost */}
          <div className="glass p-6 rounded-xl space-y-4">
            <div className="flex items-center justify-between border-b border-zinc-800 pb-4">
              <div className="flex items-center gap-2">
                <Cpu className="h-4.5 w-4.5 text-violet-400" />
                <h3 className="text-sm font-semibold text-zinc-200">Chi phí API LLM (USD)</h3>
              </div>
              <span className="text-xs text-zinc-500">7 ngày qua</span>
            </div>
            <div className="h-80">
              <ResponsiveContainer width="100%" height="100%">
                <AreaChart data={apiCostData} margin={{ top: 10, right: 10, left: -20, bottom: 0 }}>
                  <defs>
                    <linearGradient id="colorGemini" x1="0" y1="0" x2="0" y2="1">
                      <stop offset="5%" stopColor="#8b5cf6" stopOpacity={0.2}/>
                      <stop offset="95%" stopColor="#8b5cf6" stopOpacity={0}/>
                    </linearGradient>
                    <linearGradient id="colorOpenAI" x1="0" y1="0" x2="0" y2="1">
                      <stop offset="5%" stopColor="#38bdf8" stopOpacity={0.2}/>
                      <stop offset="95%" stopColor="#38bdf8" stopOpacity={0}/>
                    </linearGradient>
                  </defs>
                  <CartesianGrid strokeDasharray="3 3" stroke="#27272a" vertical={false} />
                  <XAxis dataKey="date" stroke="#71717a" fontSize={11} tickLine={false} />
                  <YAxis stroke="#71717a" fontSize={11} tickLine={false} axisLine={false} />
                  <Tooltip 
                    contentStyle={{ backgroundColor: '#18181b', borderColor: '#27272a', borderRadius: '8px' }}
                    labelStyle={{ color: '#a1a1aa', fontSize: '12px' }}
                  />
                  <Legend verticalAlign="top" height={36} iconType="circle" />
                  <Area type="monotone" dataKey="Gemini" stroke="#8b5cf6" strokeWidth={2} fillOpacity={1} fill="url(#colorGemini)" />
                  <Area type="monotone" dataKey="OpenAI" stroke="#38bdf8" strokeWidth={2} fillOpacity={1} fill="url(#colorOpenAI)" />
                </AreaChart>
              </ResponsiveContainer>
            </div>
          </div>

          {/* Chart 2: Traffic Views */}
          <div className="glass p-6 rounded-xl space-y-4">
            <div className="flex items-center justify-between border-b border-zinc-800 pb-4">
              <div className="flex items-center gap-2">
                <TrendingUp className="h-4.5 w-4.5 text-emerald-400" />
                <h3 className="text-sm font-semibold text-zinc-200">Lượt Xem (Views) Tích Lũy</h3>
              </div>
              <span className="text-xs text-zinc-500">7 ngày qua</span>
            </div>
            <div className="h-80">
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={trafficData} margin={{ top: 10, right: 10, left: -20, bottom: 0 }}>
                  <CartesianGrid strokeDasharray="3 3" stroke="#27272a" vertical={false} />
                  <XAxis dataKey="date" stroke="#71717a" fontSize={11} tickLine={false} />
                  <YAxis stroke="#71717a" fontSize={11} tickLine={false} axisLine={false} />
                  <Tooltip 
                    contentStyle={{ backgroundColor: '#18181b', borderColor: '#27272a', borderRadius: '8px' }}
                    labelStyle={{ color: '#a1a1aa', fontSize: '12px' }}
                  />
                  <Legend verticalAlign="top" height={36} iconType="circle" />
                  <Bar dataKey="TikTok" fill="#ec4899" radius={[4, 4, 0, 0]} maxBarSize={30} />
                  <Bar dataKey="YouTube" fill="#ef4444" radius={[4, 4, 0, 0]} maxBarSize={30} />
                </BarChart>
              </ResponsiveContainer>
            </div>
          </div>
        </div>

        {/* System Logs */}
        <div className="glass p-6 rounded-xl space-y-4">
          <div className="flex items-center gap-2 border-b border-zinc-800 pb-4">
            <AlertTriangle className="h-4.5 w-4.5 text-amber-400" />
            <h3 className="text-sm font-semibold text-zinc-200">Cảnh báo hệ thống & Nhật ký Agent</h3>
          </div>
          <div className="space-y-3">
            <div className="flex items-center justify-between text-xs p-3 rounded-lg bg-zinc-900 border border-zinc-800">
              <span className="text-zinc-400 font-mono">[12:45:17] [LLM Router] Provider OpenAI failed (401 Unauthorized). Retrying with Gemini...</span>
              <span className="px-2 py-0.5 rounded bg-amber-500/10 text-amber-400 font-semibold uppercase">Fallback</span>
            </div>
            <div className="flex items-center justify-between text-xs p-3 rounded-lg bg-zinc-900 border border-zinc-800">
              <span className="text-zinc-400 font-mono">[12:45:23] [RAG System] Cannot connect to Milvus at milvus:19530. Using in-memory fallback.</span>
              <span className="px-2 py-0.5 rounded bg-blue-500/10 text-blue-400 font-semibold uppercase">Info</span>
            </div>
            <div className="flex items-center justify-between text-xs p-3 rounded-lg bg-zinc-900 border border-zinc-800">
              <span className="text-zinc-400 font-mono">[12:45:24] [Celery Worker] generate_script_task failed on Gemini: Bad Request. Retrying in 30s.</span>
              <span className="px-2 py-0.5 rounded bg-red-500/10 text-red-400 font-semibold uppercase">Retry</span>
            </div>
          </div>
        </div>
      </div>
    </DashboardLayout>
  );
}
