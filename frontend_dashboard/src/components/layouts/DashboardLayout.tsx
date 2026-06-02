'use client';

import React, { useEffect, useState } from 'react';
import Link from 'next/link';
import { usePathname, useRouter } from 'next/navigation';
import { useMMOStore } from '@/store/useMMOStore';
import { api } from '@/lib/api';
import { 
  LayoutDashboard, 
  Tv, 
  MessageSquare, 
  TrendingUp, 
  Mail, 
  LogOut, 
  User as UserIcon,
  Video,
  Database
} from 'lucide-react';

export default function DashboardLayout({ children }: { children: React.ReactNode }) {
  const pathname = usePathname();
  const router = useRouter();
  const { token, user, setUser, logout } = useMMOStore();
  const [isMounted, setIsMounted] = useState(false);

  useEffect(() => {
    setIsMounted(true);
  }, []);

  useEffect(() => {
    if (!isMounted) return;

    // If not authenticated, push to login page
    if (!token) {
      router.push('/login');
      return;
    }

    // Load user profile
    if (!user) {
      api.get('/auth/me')
        .then((res) => {
          setUser(res.data);
        })
        .catch(() => {
          // Token expired or invalid
          logout();
          router.push('/login');
        });
    }
  }, [token, user, setUser, logout, router, isMounted]);

  if (!isMounted || !token) {
    return <div className="min-h-screen bg-[#09090b] flex items-center justify-center text-zinc-400">Loading auth...</div>;
  }

  const menuItems = [
    { name: 'Tổng Quan', path: '/dashboard', icon: LayoutDashboard },
    { name: 'Kênh Faceless (AI Videos)', path: '/faceless-agents', icon: Video },
    { name: 'Live Commerce (Virtual MC)', path: '/live-commerce', icon: Tv },
    { name: 'Outreach Campaigns', path: '/outreach', icon: Mail },
    { name: 'SEO Arbitrage', path: '/seo-arbitrage', icon: Database },
  ];

  return (
    <div className="min-h-screen flex bg-[#09090b] text-zinc-100">
      {/* Sidebar */}
      <aside className="w-64 border-r border-zinc-800 bg-[#09090b]/80 backdrop-blur-md flex flex-col justify-between fixed top-0 bottom-0 left-0 z-30">
        <div>
          {/* Logo */}
          <div className="h-16 flex items-center px-6 border-b border-zinc-800 gap-3">
            <div className="h-8 w-8 rounded-lg bg-violet-600 flex items-center justify-center glow-primary">
              <TrendingUp className="h-5 w-5 text-white" />
            </div>
            <span className="font-semibold text-lg bg-gradient-to-r from-violet-400 to-indigo-300 bg-clip-text text-transparent">
              MMO AI Agents
            </span>
          </div>

          {/* Navigation Links */}
          <nav className="p-4 space-y-1.5">
            {menuItems.map((item) => {
              const isActive = pathname === item.path;
              const Icon = item.icon;
              return (
                <Link
                  key={item.path}
                  href={item.path}
                  className={`flex items-center gap-3 px-3 py-2.5 rounded-lg text-sm font-medium transition-all ${
                    isActive
                      ? 'bg-violet-600/10 text-violet-400 border-l-2 border-violet-500 font-semibold'
                      : 'text-zinc-400 hover:text-zinc-200 hover:bg-zinc-800/40'
                  }`}
                >
                  <Icon className={`h-4.5 w-4.5 ${isActive ? 'text-violet-400' : 'text-zinc-400'}`} />
                  {item.name}
                </Link>
              );
            })}
          </nav>
        </div>

        {/* User Card */}
        <div className="p-4 border-t border-zinc-800">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-3 overflow-hidden">
              <div className="h-9 w-9 rounded-full bg-zinc-800 flex items-center justify-center border border-zinc-700">
                <UserIcon className="h-4.5 w-4.5 text-zinc-400" />
              </div>
              <div className="overflow-hidden">
                <p className="text-sm font-medium text-zinc-200 truncate">
                  {user?.full_name || user?.username || 'User Profile'}
                </p>
                <p className="text-xs text-zinc-500 truncate">{user?.email || 'user@example.com'}</p>
              </div>
            </div>
            <button
              onClick={() => {
                logout();
                router.push('/login');
              }}
              title="Đăng xuất"
              className="h-8 w-8 rounded-lg text-zinc-400 hover:text-red-400 hover:bg-red-500/10 flex items-center justify-center transition-all cursor-pointer"
            >
              <LogOut className="h-4.5 w-4.5" />
            </button>
          </div>
        </div>
      </aside>

      {/* Main Content Area */}
      <div className="flex-1 pl-64">
        {/* Header */}
        <header className="h-16 border-b border-zinc-800 bg-[#09090b]/40 backdrop-blur-md flex items-center justify-between px-8 sticky top-0 z-20">
          <h1 className="text-base font-medium text-zinc-200">
            {menuItems.find((item) => item.path === pathname)?.name || 'Bảng Điều Khiển'}
          </h1>
          <div className="flex items-center gap-4">
            {/* Status light */}
            <div className="flex items-center gap-2 px-3 py-1.5 rounded-full border border-emerald-500/20 bg-emerald-500/5 glow-green">
              <span className="h-2 w-2 rounded-full bg-emerald-500 animate-pulse"></span>
              <span className="text-xs text-emerald-400 font-medium">Core Nodes Connected</span>
            </div>
          </div>
        </header>

        {/* Content body */}
        <main className="p-8">
          {children}
        </main>
      </div>
    </div>
  );
}
