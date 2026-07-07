"use client";

import {
  createContext,
  useContext,
  useEffect,
  useState,
  useCallback,
  useRef,
  type ReactNode,
} from "react";
import { io, Socket } from "socket.io-client";
import { useAuth } from "./auth-provider";
import type { Message, Notification } from "@/types";

interface SocketContextType {
  socket: Socket | null;
  isConnected: boolean;
  onlineUsers: string[];
  sendMessage: (data: {
    receiver_id?: string;
    group_id?: string;
    content: string;
    message_type?: string;
  }) => void;
  joinNeighborhood: (neighborhoodId: string) => void;
  leaveNeighborhood: (neighborhoodId: string) => void;
  markTyping: (chatId: string, isTyping: boolean) => void;
  subscribeToMessages: (callback: (message: Message) => void) => () => void;
  subscribeToNotifications: (
    callback: (notification: Notification) => void
  ) => () => void;
  subscribeToTyping: (
    chatId: string,
    callback: (data: { userId: string; isTyping: boolean }) => void
  ) => () => void;
}

const SocketContext = createContext<SocketContextType | undefined>(undefined);

const WS_URL = process.env.NEXT_PUBLIC_WS_URL || "http://localhost:8000";

export function SocketProvider({ children }: { children: ReactNode }) {
  const { user, isAuthenticated } = useAuth();
  const [socket, setSocket] = useState<Socket | null>(null);
  const [isConnected, setIsConnected] = useState(false);
  const [onlineUsers, setOnlineUsers] = useState<string[]>([]);
  const socketRef = useRef<Socket | null>(null);

  useEffect(() => {
    if (!isAuthenticated || !user) {
      if (socketRef.current) {
        socketRef.current.disconnect();
        socketRef.current = null;
        setSocket(null);
        setIsConnected(false);
      }
      return;
    }

    const accessToken = localStorage.getItem("access_token");
    const newSocket = io(WS_URL, {
      auth: { token: accessToken },
      transports: ["websocket", "polling"],
      reconnection: true,
      reconnectionAttempts: 10,
      reconnectionDelay: 1000,
      reconnectionDelayMax: 5000,
    });

    socketRef.current = newSocket;

    newSocket.on("connect", () => {
      setIsConnected(true);
      newSocket.emit("user:online", { userId: user.id });
    });

    newSocket.on("disconnect", () => {
      setIsConnected(false);
    });

    newSocket.on("connect_error", (error) => {
      console.error("Socket connection error:", error.message);
      setIsConnected(false);
    });

    newSocket.on("users:online", (users: string[]) => {
      setOnlineUsers(users);
    });

    newSocket.on("user:status", (data: { userId: string; status: string }) => {
      setOnlineUsers((prev) => {
        if (data.status === "online") {
          return prev.includes(data.userId) ? prev : [...prev, data.userId];
        }
        return prev.filter((id) => id !== data.userId);
      });
    });

    setSocket(newSocket);

    return () => {
      newSocket.disconnect();
      socketRef.current = null;
    };
  }, [isAuthenticated, user]);

  const sendMessage = useCallback(
    (data: {
      receiver_id?: string;
      group_id?: string;
      content: string;
      message_type?: string;
    }) => {
      if (socketRef.current?.connected) {
        socketRef.current.emit("message:send", data);
      }
    },
    []
  );

  const joinNeighborhood = useCallback((neighborhoodId: string) => {
    if (socketRef.current?.connected) {
      socketRef.current.emit("neighborhood:join", { neighborhoodId });
    }
  }, []);

  const leaveNeighborhood = useCallback((neighborhoodId: string) => {
    if (socketRef.current?.connected) {
      socketRef.current.emit("neighborhood:leave", { neighborhoodId });
    }
  }, []);

  const markTyping = useCallback((chatId: string, typing: boolean) => {
    if (socketRef.current?.connected) {
      socketRef.current.emit("typing", { chatId, isTyping: typing });
    }
  }, []);

  const subscribeToMessages = useCallback(
    (callback: (message: Message) => void) => {
      socketRef.current?.on("message:new", callback);
      return () => {
        socketRef.current?.off("message:new", callback);
      };
    },
    []
  );

  const subscribeToNotifications = useCallback(
    (callback: (notification: Notification) => void) => {
      socketRef.current?.on("notification:new", callback);
      return () => {
        socketRef.current?.off("notification:new", callback);
      };
    },
    []
  );

  const subscribeToTyping = useCallback(
    (
      chatId: string,
      callback: (data: { userId: string; isTyping: boolean }) => void
    ) => {
      socketRef.current?.on(`typing:${chatId}`, callback);
      return () => {
        socketRef.current?.off(`typing:${chatId}`, callback);
      };
    },
    []
  );

  return (
    <SocketContext.Provider
      value={{
        socket,
        isConnected,
        onlineUsers,
        sendMessage,
        joinNeighborhood,
        leaveNeighborhood,
        markTyping,
        subscribeToMessages,
        subscribeToNotifications,
        subscribeToTyping,
      }}
    >
      {children}
    </SocketContext.Provider>
  );
}

export function useSocket() {
  const context = useContext(SocketContext);
  if (context === undefined) {
    throw new Error("useSocket must be used within a SocketProvider");
  }
  return context;
}
