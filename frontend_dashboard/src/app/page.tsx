'use client';

import { useEffect } from 'react';
import { useRouter } from 'next/navigation';
import { useMMOStore } from '@/store/useMMOStore';

export default function Home() {
  const router = useRouter();
  const { token } = useMMOStore();

  useEffect(() => {
    if (token) {
      router.push('/dashboard');
    } else {
      router.push('/login');
    }
  }, [token, router]);

  return (
    <div className="min-h-screen bg-[#09090b] flex items-center justify-center text-zinc-400">
      Đang chuyển hướng...
    </div>
  );
}
