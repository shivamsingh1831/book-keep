// SocketContext.tsx
import React, { createContext, useContext, useEffect, useState } from 'react';
import { io, Socket } from 'socket.io-client';
import { useSelector } from 'react-redux';
import { RootState } from '../../../Store'; // Adjust if needed

export const SocketContext = createContext<Socket | null>(null);

export const SocketProvider = ({ children }: { children: React.ReactNode }) => {
  const [socket, setSocket] = useState<Socket | null>(null);
  const access = useSelector((state: RootState) => state.common.token);

  useEffect(() => {
    if (!access) return;

    const socketInstance = io('https://bookkeepai-backend.projectlabs.in/', {
      query: { authorization: access }, // pass your actual access token
      transports: ['websocket'], // :white_check_mark: force websocket only
      withCredentials: true, // Optional, for cross-origin credentials
      reconnection: true,
      reconnectionAttempts: 10,
      reconnectionDelay: 3000,
    });

    setSocket(socketInstance);

    socketInstance.on('connect', () => {
      console.log('✅ Socket connected:', socketInstance.id);
    });

    socketInstance.on('disconnect', (reason) => {
      console.warn('⚠️ Socket disconnected:', reason);
    });

    return () => {
      socketInstance.disconnect();
    };
  }, [access]);

  return (
    <SocketContext.Provider value={socket}>{children}</SocketContext.Provider>
  );
};

export const useSocket = () => useContext(SocketContext);
