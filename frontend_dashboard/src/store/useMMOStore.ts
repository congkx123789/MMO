import { create } from 'zustand';

interface Channel {
  id: string;
  name: string;
  niche: string;
  description: string;
  target_language: string;
  agent_type: string;
}

interface User {
  id: string;
  email: string;
  username: string;
  full_name?: string;
  role: string;
}

interface MMOState {
  token: string | null;
  user: User | null;
  channels: Channel[];
  selectedChannelId: string | null;
  setToken: (token: string | null) => void;
  setUser: (user: User | null) => void;
  setChannels: (channels: Channel[]) => void;
  setSelectedChannelId: (id: string | null) => void;
  logout: () => void;
}

export const useMMOStore = create<MMOState>((set) => ({
  token: typeof window !== 'undefined' ? localStorage.getItem('mmo_token') : null,
  user: null,
  channels: [],
  selectedChannelId: null,
  setToken: (token) => {
    if (token) {
      localStorage.setItem('mmo_token', token);
    } else {
      localStorage.removeItem('mmo_token');
    }
    set({ token });
  },
  setUser: (user) => set({ user }),
  setChannels: (channels) => set({ channels }),
  setSelectedChannelId: (selectedChannelId) => set({ selectedChannelId }),
  logout: () => {
    localStorage.removeItem('mmo_token');
    set({ token: null, user: null, channels: [], selectedChannelId: null });
  },
}));
