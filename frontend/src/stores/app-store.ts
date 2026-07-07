import { create } from "zustand";
import { persist } from "zustand/middleware";

interface AppState {
  theme: "light" | "dark" | "system";
  sidebarOpen: boolean;
  sidebarMobileOpen: boolean;
  notificationUnreadCount: number;
  onlineUsers: string[];
  currentNeighborhood: string | null;
  createPostOpen: boolean;
  searchOpen: boolean;

  setTheme: (theme: "light" | "dark" | "system") => void;
  toggleSidebar: () => void;
  setSidebarOpen: (open: boolean) => void;
  setSidebarMobileOpen: (open: boolean) => void;
  setNotificationCount: (count: number) => void;
  updateOnlineUsers: (users: string[]) => void;
  setCurrentNeighborhood: (neighborhoodId: string | null) => void;
  setCreatePostOpen: (open: boolean) => void;
  setSearchOpen: (open: boolean) => void;
}

export const useAppStore = create<AppState>()(
  persist(
    (set) => ({
      theme: "system",
      sidebarOpen: true,
      sidebarMobileOpen: false,
      notificationUnreadCount: 0,
      onlineUsers: [],
      currentNeighborhood: null,
      createPostOpen: false,
      searchOpen: false,

      setTheme: (theme) => set({ theme }),
      toggleSidebar: () => set((state) => ({ sidebarOpen: !state.sidebarOpen })),
      setSidebarOpen: (open) => set({ sidebarOpen: open }),
      setSidebarMobileOpen: (open) => set({ sidebarMobileOpen: open }),
      setNotificationCount: (count) => set({ notificationUnreadCount: count }),
      updateOnlineUsers: (users) => set({ onlineUsers: users }),
      setCurrentNeighborhood: (neighborhoodId) =>
        set({ currentNeighborhood: neighborhoodId }),
      setCreatePostOpen: (open) => set({ createPostOpen: open }),
      setSearchOpen: (open) => set({ searchOpen: open }),
    }),
    {
      name: "localconnect-app",
      partialize: (state) => ({
        theme: state.theme,
        sidebarOpen: state.sidebarOpen,
        currentNeighborhood: state.currentNeighborhood,
      }),
    }
  )
);
