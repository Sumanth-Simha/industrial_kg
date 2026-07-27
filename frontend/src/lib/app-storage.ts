import type { ChatThread } from "@/components/chat/types";

export type ThemeMode = "light" | "dark" | "system";
export type FontSize = "small" | "medium" | "large";
export type ChatWidth = "compact" | "comfortable" | "wide";
export type SignInMethod = "Email" | "Google";

export interface AppSettings {
  theme: ThemeMode;
  fontSize: FontSize;
  chatWidth: ChatWidth;
  animations: boolean;
  autoScroll: boolean;
  showTimestamps: boolean;
}

export interface UserProfile {
  fullName: string;
  username: string;
  email: string;
  profilePicture: string;
  signInMethod: SignInMethod;
  accountCreatedAt: number;
  lastLogin: number;
}

export interface ChatState {
  threads: ChatThread[];
  activeId: string | null;
}

export const STORAGE_KEYS = {
  settings: "industrial-kg-settings",
  profile: "industrial-kg-profile",
  chat: "industrial-kg-chat-state",
} as const;

export const SETTINGS_UPDATED_EVENT = "industrial-kg-settings-updated";
export const PROFILE_UPDATED_EVENT = "industrial-kg-profile-updated";
export const CHAT_HISTORY_CLEARED_EVENT = "industrial-kg-chat-history-cleared";

export const defaultSettings: AppSettings = {
  theme: "system",
  fontSize: "medium",
  chatWidth: "comfortable",
  animations: true,
  autoScroll: true,
  showTimestamps: true,
};

export const defaultProfile: UserProfile = {
  fullName: "",
  username: "",
  email: "",
  profilePicture: "",
  signInMethod: "Email",
  accountCreatedAt: 0,
  lastLogin: 0,
};

function isBrowser() {
  return typeof window !== "undefined";
}

function parseJSON<T>(value: string | null, fallback: T): T {
  if (!value) return fallback;
  try {
    return JSON.parse(value) as T;
  } catch {
    return fallback;
  }
}

function readStorage<T>(key: string, fallback: T): T {
  if (!isBrowser()) return fallback;
  return parseJSON<T>(window.localStorage.getItem(key), fallback);
}

function writeStorage(key: string, value: unknown, eventName: string) {
  if (!isBrowser()) return;
  window.localStorage.setItem(key, JSON.stringify(value));
  window.dispatchEvent(new Event(eventName));
}

function removeStorage(key: string, eventName: string) {
  if (!isBrowser()) return;
  window.localStorage.removeItem(key);
  window.dispatchEvent(new Event(eventName));
}

function clampValue<T extends string>(value: unknown, allowed: readonly T[], fallback: T): T {
  return allowed.includes(value as T) ? (value as T) : fallback;
}

function trimOrFallback(value: unknown, fallback = "") {
  return typeof value === "string" ? value.trim() : fallback;
}

export function deriveUsername(email: string) {
  const localPart = email.split("@")[0] || "user";
  return (
    localPart
      .toLowerCase()
      .replace(/[^a-z0-9._-]+/g, "-")
      .replace(/^-+|-+$/g, "") || "user"
  );
}

export function loadSettings(): AppSettings {
  const raw = readStorage<Partial<AppSettings>>(STORAGE_KEYS.settings, {});
  return {
    theme: clampValue(raw.theme, ["light", "dark", "system"], defaultSettings.theme),
    fontSize: clampValue(raw.fontSize, ["small", "medium", "large"], defaultSettings.fontSize),
    chatWidth: clampValue(
      raw.chatWidth,
      ["compact", "comfortable", "wide"],
      defaultSettings.chatWidth,
    ),
    animations: typeof raw.animations === "boolean" ? raw.animations : defaultSettings.animations,
    autoScroll: typeof raw.autoScroll === "boolean" ? raw.autoScroll : defaultSettings.autoScroll,
    showTimestamps:
      typeof raw.showTimestamps === "boolean" ? raw.showTimestamps : defaultSettings.showTimestamps,
  };
}

export function saveSettings(settings: AppSettings) {
  writeStorage(STORAGE_KEYS.settings, settings, SETTINGS_UPDATED_EVENT);
}

export function loadProfile(): UserProfile {
  const raw = readStorage<Partial<UserProfile>>(STORAGE_KEYS.profile, {});
  return {
    fullName: trimOrFallback(raw.fullName, defaultProfile.fullName),
    username: trimOrFallback(raw.username, defaultProfile.username),
    email: trimOrFallback(raw.email, defaultProfile.email),
    profilePicture: trimOrFallback(raw.profilePicture, defaultProfile.profilePicture),
    signInMethod: clampValue(raw.signInMethod, ["Email", "Google"], defaultProfile.signInMethod),
    accountCreatedAt:
      typeof raw.accountCreatedAt === "number"
        ? raw.accountCreatedAt
        : defaultProfile.accountCreatedAt,
    lastLogin: typeof raw.lastLogin === "number" ? raw.lastLogin : defaultProfile.lastLogin,
  };
}

export function saveProfile(profile: UserProfile) {
  writeStorage(STORAGE_KEYS.profile, profile, PROFILE_UPDATED_EVENT);
}

export function upsertLoggedInProfile({
  email,
  fullName,
  signInMethod = "Email",
  profilePicture,
}: {
  email: string;
  fullName?: string;
  signInMethod?: SignInMethod;
  profilePicture?: string;
}) {
  const existing = loadProfile();
  const now = Date.now();
  const next: UserProfile = {
    ...existing,
    email: email.trim(),
    fullName:
      trimOrFallback(fullName, existing.fullName || email.split("@")[0] || "User") ||
      existing.fullName ||
      "User",
    username: existing.username || deriveUsername(email),
    profilePicture: profilePicture ?? existing.profilePicture,
    signInMethod,
    accountCreatedAt: existing.accountCreatedAt || now,
    lastLogin: now,
  };

  saveProfile(next);
  return next;
}

export function loadChatState(): ChatState {
  const fallback: ChatState = { threads: [], activeId: null };
  return readStorage<ChatState>(STORAGE_KEYS.chat, fallback);
}

export function saveChatState(state: ChatState) {
  writeStorage(STORAGE_KEYS.chat, state, "industrial-kg-chat-state-updated");
}

export function clearChatHistory() {
  removeStorage(STORAGE_KEYS.chat, CHAT_HISTORY_CLEARED_EVENT);
}

export function exportChatHistory() {
  const state = loadChatState();
  return JSON.stringify(
    {
      exportedAt: new Date().toISOString(),
      ...state,
    },
    null,
    2,
  );
}

function resolveTheme(theme: ThemeMode) {
  if (theme !== "system") return theme;
  if (!isBrowser()) return "dark";
  return window.matchMedia("(prefers-color-scheme: dark)").matches ? "dark" : "light";
}

function fontSizeToPixels(fontSize: FontSize) {
  switch (fontSize) {
    case "small":
      return "15px";
    case "large":
      return "17px";
    default:
      return "16px";
  }
}

export function applyDocumentPreferences(settings: AppSettings) {
  if (!isBrowser()) return;

  const root = document.documentElement;
  const theme = resolveTheme(settings.theme);

  root.classList.toggle("dark", theme === "dark");
  root.classList.toggle("animations-off", !settings.animations);
  root.style.colorScheme = theme;
  root.style.fontSize = fontSizeToPixels(settings.fontSize);
}
