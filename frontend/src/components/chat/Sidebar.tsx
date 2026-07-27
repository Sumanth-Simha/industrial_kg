import { useState } from "react";
import {
  LogOut,
  MessageSquarePlus,
  PanelLeftClose,
  PanelLeftOpen,
  Settings,
  Trash2,
  User,
} from "lucide-react";
import { useNavigate } from "@tanstack/react-router";
import { BrandMark, Logo } from "@/components/brand/Logo";
import type { ChatThread } from "./types";
import { cn } from "@/lib/utils";

interface Props {
  threads: ChatThread[];
  activeId: string;
  onSelect: (id: string) => void;
  onNew: () => void;
  onDelete: (id: string) => void;
  collapsed: boolean;
  onToggle: () => void;
}

export function Sidebar({
  threads,
  activeId,
  onSelect,
  onNew,
  onDelete,
  collapsed,
  onToggle,
}: Props) {
  const navigate = useNavigate();

  return (
    <aside
      className={cn(
        "relative h-full flex flex-col border-r border-border/60 bg-surface/50 backdrop-blur transition-all duration-300",
        collapsed ? "w-[68px]" : "w-[280px]",
      )}
    >
      <div className="flex items-center justify-between h-14 px-3 border-b border-border/60">
        {collapsed ? (
          <div className="mx-auto">
            <Logo size={28} />
          </div>
        ) : (
          <BrandMark compact />
        )}
        <button
          onClick={onToggle}
          className={cn(
            "h-8 w-8 rounded-lg text-muted-foreground hover:bg-surface-2 hover:text-foreground inline-flex items-center justify-center transition",
            collapsed && "absolute -right-3 top-4 bg-surface border border-border shadow",
          )}
          aria-label="Toggle sidebar"
        >
          {collapsed ? <PanelLeftOpen size={15} /> : <PanelLeftClose size={15} />}
        </button>
      </div>

      <div className="p-3">
        <button
          onClick={onNew}
          className={cn(
            "w-full inline-flex items-center gap-2 rounded-lg bg-primary/15 border border-primary/30 text-primary-glow hover:bg-primary/25 transition h-10",
            collapsed ? "justify-center px-0" : "px-3",
          )}
        >
          <MessageSquarePlus size={16} />
          {!collapsed && <span className="text-sm font-medium">New chat</span>}
        </button>
      </div>

      {!collapsed && (
        <div className="px-3 pt-1 text-[10px] uppercase tracking-wider text-muted-foreground">
          Recent
        </div>
      )}

      <nav className="flex-1 overflow-y-auto scrollbar-thin px-2 py-2 space-y-0.5">
        {threads.map((t) => {
          const active = t.id === activeId;
          return (
            <div
              key={t.id}
              className={cn(
                "group flex items-center gap-2 rounded-lg text-sm cursor-pointer transition",
                active
                  ? "bg-primary/15 text-foreground"
                  : "text-muted-foreground hover:bg-surface-2 hover:text-foreground",
                collapsed ? "justify-center h-9 w-11 mx-auto" : "px-2.5 h-9",
              )}
              onClick={() => onSelect(t.id)}
              title={t.title}
            >
              {collapsed ? (
                <span className="text-xs font-mono">{t.title.slice(0, 2).toUpperCase()}</span>
              ) : (
                <>
                  <span className="truncate flex-1">{t.title || "New chat"}</span>
                  <button
                    onClick={(e) => {
                      e.stopPropagation();
                      onDelete(t.id);
                    }}
                    className="opacity-0 group-hover:opacity-100 h-6 w-6 rounded hover:bg-destructive/20 hover:text-destructive inline-flex items-center justify-center transition"
                    aria-label="Delete chat"
                  >
                    <Trash2 size={12} />
                  </button>
                </>
              )}
            </div>
          );
        })}
      </nav>

      <div className="border-t border-border/60 p-2 space-y-0.5">
        <SidebarAction
          icon={<Settings size={15} />}
          label="Settings"
          collapsed={collapsed}
          onClick={() => navigate({ to: "/settings" })}
        />
        <SidebarAction
          icon={<User size={15} />}
          label="Profile"
          collapsed={collapsed}
          onClick={() => navigate({ to: "/settings", hash: "profile" })}
        />
        <SidebarAction
          icon={<LogOut size={15} />}
          label="Logout"
          collapsed={collapsed}
          onClick={() => navigate({ to: "/login" })}
          danger
        />
      </div>
    </aside>
  );
}

function SidebarAction({
  icon,
  label,
  collapsed,
  onClick,
  danger,
}: {
  icon: React.ReactNode;
  label: string;
  collapsed: boolean;
  onClick?: () => void;
  danger?: boolean;
}) {
  return (
    <button
      onClick={onClick}
      className={cn(
        "w-full inline-flex items-center gap-2 rounded-lg h-9 text-sm transition",
        collapsed ? "justify-center" : "px-2.5",
        danger
          ? "text-muted-foreground hover:bg-destructive/15 hover:text-destructive"
          : "text-muted-foreground hover:bg-surface-2 hover:text-foreground",
      )}
    >
      {icon}
      {!collapsed && <span>{label}</span>}
    </button>
  );
}
