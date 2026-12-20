import { Navigate } from "react-router-dom";
import type { ReactNode } from "react";
import { useAuth } from "../context/AuthContext";

interface Props {
  children: ReactNode;
  requireOperator?: boolean;
}

export function ProtectedRoute({ children, requireOperator = false }: Props) {
  const { user, loading } = useAuth();

  if (loading) {
    return (
      <div className="flex min-h-[60vh] items-center justify-center text-slate-400">
        Loading...
      </div>
    );
  }

  if (!user) {
    return <Navigate to="/login" replace />;
  }

  if (requireOperator && user.role !== "operator") {
    return <Navigate to="/" replace />;
  }

  return <>{children}</>;
}