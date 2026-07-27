import { createFileRoute, useLocation, useNavigate } from "@tanstack/react-router";
import { useEffect, useMemo, useRef, useState } from "react";
import {
  ArrowLeft,
  Download,
  ImagePlus,
  Monitor,
  Palette,
  Sparkles,
  Trash2,
  User,
  Moon,
  Sun,
} from "lucide-react";
import { BrandMark } from "@/components/brand/Logo";
import { Avatar, AvatarFallback, AvatarImage } from "@/components/ui/avatar";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Field } from "@/components/ui/Field";
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from "@/components/ui/select";
import { Separator } from "@/components/ui/separator";
import { Switch } from "@/components/ui/switch";
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs";
import { toast } from "sonner";
import {
  applyDocumentPreferences,
  clearChatHistory,
  exportChatHistory,
  loadProfile,
  loadSettings,
  saveProfile,
  saveSettings,
  type AppSettings,
  type ChatWidth,
  type FontSize,
  type ThemeMode,
  type UserProfile,
} from "@/lib/app-storage";
import { cn } from "@/lib/utils";

export const Route = createFileRoute("/settings")({
  component: SettingsPage,
});

type TabKey = "appearance" | "chat" | "profile";

const chatWidthOptions: Array<{ value: ChatWidth; label: string; description: string }> = [
  { value: "compact", label: "Compact", description: "Tighter reading width for focused work." },
  { value: "comfortable", label: "Comfortable", description: "Balanced spacing for everyday use." },
  { value: "wide", label: "Wide", description: "Expanded width for long technical answers." },
];

const fontSizeOptions: Array<{ value: FontSize; label: string }> = [
  { value: "small", label: "Small" },
  { value: "medium", label: "Medium" },
  { value: "large", label: "Large" },
];

const themeOptions: Array<{ value: ThemeMode; label: string; icon: typeof Sun }> = [
  { value: "light", label: "Light", icon: Sun },
  { value: "dark", label: "Dark", icon: Moon },
  { value: "system", label: "System", icon: Monitor },
];

function SettingsPage() {
  const navigate = useNavigate();
  const location = useLocation();
  const avatarInputRef = useRef<HTMLInputElement>(null);
  const [settings, setSettings] = useState<AppSettings>(() => loadSettings());
  const [profile, setProfile] = useState<UserProfile>(() => loadProfile());
  const [activeTab, setActiveTab] = useState<TabKey>("appearance");

  useEffect(() => {
    applyDocumentPreferences(settings);
    saveSettings(settings);
  }, [settings]);

  useEffect(() => {
    saveProfile(profile);
  }, [profile]);

  useEffect(() => {
    const hash = location.hash.replace("#", "");
    if (hash === "chat" || hash === "profile" || hash === "appearance") {
      setActiveTab(hash);
    }
  }, [location.hash]);

  function updateSetting<K extends keyof AppSettings>(key: K, value: AppSettings[K]) {
    setSettings((current) => ({ ...current, [key]: value }));
  }

  function updateProfile<K extends keyof UserProfile>(key: K, value: UserProfile[K]) {
    setProfile((current) => ({ ...current, [key]: value }));
  }

  function handleAvatarUpload(file: File | null) {
    if (!file) return;
    const reader = new FileReader();
    reader.onload = () => {
      updateProfile("profilePicture", typeof reader.result === "string" ? reader.result : "");
      toast.success("Profile picture updated");
    };
    reader.readAsDataURL(file);
  }

  function handleClearChatHistory() {
    const confirmed = window.confirm("Clear the saved chat history in this browser?");
    if (!confirmed) return;
    clearChatHistory();
    toast.success("Chat history cleared");
  }

  function handleExportChat() {
    const payload = exportChatHistory();
    const blob = new Blob([payload], { type: "application/json" });
    const href = URL.createObjectURL(blob);
    const anchor = document.createElement("a");
    anchor.href = href;
    anchor.download = `industrial-kg-chat-${new Date().toISOString().slice(0, 10)}.json`;
    anchor.click();
    URL.revokeObjectURL(href);
    toast.success("Chat history exported");
  }

  const displayName = profile.fullName || "Your profile";
  const avatarLabel = useMemo(() => {
    const source = displayName || profile.username || profile.email || "U";
    return (
      source
        .split(" ")
        .filter(Boolean)
        .slice(0, 2)
        .map((part) => part[0]?.toUpperCase())
        .join("") || "U"
    );
  }, [displayName, profile.email, profile.username]);

  const profileReady = Boolean(profile.email || profile.fullName || profile.username);

  return (
    <div className="relative min-h-screen overflow-hidden">
      <div className="absolute inset-0 grid-bg opacity-30 pointer-events-none" />
      <div className="absolute -top-40 left-1/2 -translate-x-1/2 h-[560px] w-[900px] rounded-full bg-primary/15 blur-[120px] pointer-events-none" />

      <div className="relative mx-auto max-w-7xl px-4 md:px-8 py-6 md:py-8">
        <div className="flex flex-col gap-4 md:flex-row md:items-start md:justify-between">
          <div className="space-y-3">
            <div className="flex items-center gap-3">
              <BrandMark />
              <span className="inline-flex items-center gap-1.5 rounded-full glass px-3 py-1 text-xs text-muted-foreground">
                <Sparkles size={12} className="text-primary-glow" />
                Local browser settings
              </span>
            </div>
            <div>
              <h1 className="font-display text-3xl md:text-4xl font-semibold tracking-tight">
                Settings
              </h1>
              <p className="mt-1 text-sm text-muted-foreground max-w-2xl">
                Personalize the app, manage your chat experience, and review the currently logged-in
                profile.
              </p>
            </div>
          </div>

          <div className="flex items-center gap-2">
            <Button variant="outline" onClick={() => navigate({ to: "/chat" })}>
              <ArrowLeft size={16} />
              Back to chat
            </Button>
          </div>
        </div>

        <div className="mt-8 grid gap-6 xl:grid-cols-[360px_minmax(0,1fr)]">
          <Card className="glass border-border/60 bg-surface/55 shadow-xl shadow-black/10">
            <CardHeader className="pb-4">
              <CardDescription>Current profile</CardDescription>
              <CardTitle className="text-2xl font-display">{displayName}</CardTitle>
            </CardHeader>
            <CardContent className="space-y-5">
              <div className="flex items-start gap-4">
                <Avatar className="h-16 w-16 ring-1 ring-border/60 ring-offset-2 ring-offset-background">
                  <AvatarImage src={profile.profilePicture || undefined} alt={displayName} />
                  <AvatarFallback className="text-base font-semibold bg-primary/15 text-primary-glow">
                    {avatarLabel}
                  </AvatarFallback>
                </Avatar>
                <div className="min-w-0 flex-1">
                  <div className="text-xs uppercase tracking-wider text-muted-foreground">
                    Currently signed in
                  </div>
                  <div className="mt-1 break-words text-sm text-foreground">
                    {profile.email || "No email stored yet"}
                  </div>
                  <div className="mt-2 inline-flex items-center rounded-full bg-primary/10 px-2.5 py-1 text-xs font-medium text-primary-glow">
                    {profile.signInMethod} sign-in
                  </div>
                </div>
              </div>

              <Separator />

              <div className="grid grid-cols-2 gap-3 text-sm">
                <StatCard label="Account created" value={formatDate(profile.accountCreatedAt)} />
                <StatCard label="Last login" value={formatDate(profile.lastLogin)} />
                <StatCard
                  label="Username"
                  value={profile.username ? `@${profile.username}` : "Not set"}
                />
                <StatCard label="Stored locally" value={profileReady ? "Yes" : "Pending"} />
              </div>

              <div className="rounded-xl border border-border/60 bg-background/60 p-4 text-sm text-muted-foreground">
                Profile edits are stored locally in this browser and restored on refresh.
              </div>
            </CardContent>
          </Card>

          <Tabs
            value={activeTab}
            onValueChange={(value) => setActiveTab(value as TabKey)}
            className="w-full"
          >
            <TabsList className="grid h-auto w-full grid-cols-3 gap-1 bg-surface/60 p-1 rounded-xl border border-border/60">
              <TabsTrigger value="appearance" className="h-10 rounded-lg">
                <Palette size={14} /> Appearance
              </TabsTrigger>
              <TabsTrigger value="chat" className="h-10 rounded-lg">
                <Sparkles size={14} /> Chat
              </TabsTrigger>
              <TabsTrigger value="profile" className="h-10 rounded-lg">
                <User size={14} /> Profile
              </TabsTrigger>
            </TabsList>

            <TabsContent value="appearance" className="mt-6">
              <SectionCard
                title="Appearance"
                description="Tune the visual presentation of the app and its reading rhythm."
              >
                <div className="grid gap-5 lg:grid-cols-2">
                  <SettingField
                    label="Theme"
                    description="Choose between light, dark, or match your system preference."
                  >
                    <Select
                      value={settings.theme}
                      onValueChange={(value) => updateSetting("theme", value as ThemeMode)}
                    >
                      <SelectTrigger>
                        <SelectValue placeholder="Select theme" />
                      </SelectTrigger>
                      <SelectContent>
                        {themeOptions.map((option) => {
                          const Icon = option.icon;
                          return (
                            <SelectItem key={option.value} value={option.value}>
                              <span className="inline-flex items-center gap-2">
                                <Icon size={14} /> {option.label}
                              </span>
                            </SelectItem>
                          );
                        })}
                      </SelectContent>
                    </Select>
                  </SettingField>

                  <SettingField
                    label="Font size"
                    description="Scale the interface text for readability and density."
                  >
                    <Select
                      value={settings.fontSize}
                      onValueChange={(value) => updateSetting("fontSize", value as FontSize)}
                    >
                      <SelectTrigger>
                        <SelectValue placeholder="Select font size" />
                      </SelectTrigger>
                      <SelectContent>
                        {fontSizeOptions.map((option) => (
                          <SelectItem key={option.value} value={option.value}>
                            {option.label}
                          </SelectItem>
                        ))}
                      </SelectContent>
                    </Select>
                  </SettingField>

                  <SettingField
                    label="Chat width"
                    description="Adjust how wide the chat surface feels on larger screens."
                  >
                    <Select
                      value={settings.chatWidth}
                      onValueChange={(value) => updateSetting("chatWidth", value as ChatWidth)}
                    >
                      <SelectTrigger>
                        <SelectValue placeholder="Select chat width" />
                      </SelectTrigger>
                      <SelectContent>
                        {chatWidthOptions.map((option) => (
                          <SelectItem key={option.value} value={option.value}>
                            <div className="flex flex-col items-start gap-0.5 text-left">
                              <span>{option.label}</span>
                              <span className="text-xs text-muted-foreground">
                                {option.description}
                              </span>
                            </div>
                          </SelectItem>
                        ))}
                      </SelectContent>
                    </Select>
                  </SettingField>

                  <SettingField
                    label="Animations"
                    description="Enable motion for transitions, reveals, and micro-interactions."
                  >
                    <ToggleRow
                      checked={settings.animations}
                      onCheckedChange={(checked) => updateSetting("animations", checked)}
                    />
                  </SettingField>
                </div>
              </SectionCard>
            </TabsContent>

            <TabsContent value="chat" className="mt-6">
              <SectionCard
                title="Chat preferences"
                description="Control conversation behavior, history, and message details."
              >
                <div className="space-y-4">
                  <PreferenceRow
                    title="Auto-scroll"
                    description="Keep the latest assistant response in view while messages arrive."
                    control={
                      <ToggleRow
                        checked={settings.autoScroll}
                        onCheckedChange={(checked) => updateSetting("autoScroll", checked)}
                      />
                    }
                  />
                  <Separator />
                  <PreferenceRow
                    title="Show timestamps"
                    description="Display message timestamps in the chat transcript."
                    control={
                      <ToggleRow
                        checked={settings.showTimestamps}
                        onCheckedChange={(checked) => updateSetting("showTimestamps", checked)}
                      />
                    }
                  />
                  <Separator />
                  <div className="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
                    <div>
                      <div className="font-medium text-foreground">Clear chat history</div>
                      <div className="text-sm text-muted-foreground">
                        Remove the saved chat transcript from this browser.
                      </div>
                    </div>
                    <Button variant="destructive" onClick={handleClearChatHistory}>
                      <Trash2 size={16} /> Clear history
                    </Button>
                  </div>
                  <Separator />
                  <div className="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
                    <div>
                      <div className="font-medium text-foreground">Export chat</div>
                      <div className="text-sm text-muted-foreground">
                        Download a JSON export of the saved chat state.
                      </div>
                    </div>
                    <Button variant="outline" onClick={handleExportChat}>
                      <Download size={16} /> Export JSON
                    </Button>
                  </div>
                </div>
              </SectionCard>
            </TabsContent>

            <TabsContent value="profile" className="mt-6">
              <SectionCard
                title="Profile"
                description="Review the signed-in user and edit the local profile details."
              >
                <div className="grid gap-6 lg:grid-cols-[minmax(0,1fr)_260px]">
                  <div className="space-y-4">
                    <Field
                      label="Full Name"
                      name="fullName"
                      value={profile.fullName}
                      onChange={(event) => updateProfile("fullName", event.target.value)}
                      placeholder="Ada Lovelace"
                      icon={<User size={16} />}
                    />
                    <Field
                      label="Username"
                      name="username"
                      value={profile.username}
                      onChange={(event) => updateProfile("username", event.target.value)}
                      placeholder="ada"
                    />
                    <Field
                      label="Email Address"
                      name="email"
                      value={profile.email}
                      readOnly
                      disabled
                      placeholder="you@example.com"
                      icon={<Monitor size={16} />}
                    />
                  </div>

                  <div className="space-y-4 rounded-2xl border border-border/60 bg-background/50 p-4">
                    <div className="text-sm font-medium text-foreground">Profile picture</div>
                    <div className="flex items-center gap-4">
                      <Avatar className="h-20 w-20 ring-1 ring-border/60">
                        <AvatarImage src={profile.profilePicture || undefined} alt={displayName} />
                        <AvatarFallback className="text-lg font-semibold bg-primary/15 text-primary-glow">
                          {avatarLabel}
                        </AvatarFallback>
                      </Avatar>
                      <div className="space-y-2">
                        <Button variant="outline" onClick={() => avatarInputRef.current?.click()}>
                          <ImagePlus size={16} /> Upload image
                        </Button>
                        <input
                          ref={avatarInputRef}
                          type="file"
                          accept="image/*"
                          className="hidden"
                          onChange={(event) => handleAvatarUpload(event.target.files?.[0] ?? null)}
                        />
                        <p className="text-xs text-muted-foreground">
                          Stored as a local data URL in this browser.
                        </p>
                      </div>
                    </div>

                    <Separator />

                    <div className="space-y-3 text-sm">
                      <InfoRow label="Sign-in method" value={profile.signInMethod} />
                      <InfoRow
                        label="Account created"
                        value={formatDate(profile.accountCreatedAt)}
                      />
                      <InfoRow label="Last login" value={formatDate(profile.lastLogin)} />
                    </div>
                  </div>
                </div>
              </SectionCard>
            </TabsContent>
          </Tabs>
        </div>
      </div>
    </div>
  );
}

function SectionCard({
  title,
  description,
  children,
}: {
  title: string;
  description: string;
  children: React.ReactNode;
}) {
  return (
    <Card className="glass border-border/60 bg-surface/55 shadow-xl shadow-black/10">
      <CardHeader className="space-y-1.5">
        <CardTitle className="text-xl font-display">{title}</CardTitle>
        <CardDescription>{description}</CardDescription>
      </CardHeader>
      <CardContent>{children}</CardContent>
    </Card>
  );
}

function SettingField({
  label,
  description,
  children,
}: {
  label: string;
  description: string;
  children: React.ReactNode;
}) {
  return (
    <div className="space-y-2">
      <div>
        <div className="text-sm font-medium text-foreground">{label}</div>
        <div className="text-sm text-muted-foreground">{description}</div>
      </div>
      {children}
    </div>
  );
}

function PreferenceRow({
  title,
  description,
  control,
}: {
  title: string;
  description: string;
  control: React.ReactNode;
}) {
  return (
    <div className="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
      <div>
        <div className="font-medium text-foreground">{title}</div>
        <div className="text-sm text-muted-foreground">{description}</div>
      </div>
      {control}
    </div>
  );
}

function ToggleRow({
  checked,
  onCheckedChange,
}: {
  checked: boolean;
  onCheckedChange: (checked: boolean) => void;
}) {
  return <Switch checked={checked} onCheckedChange={onCheckedChange} />;
}

function InfoRow({ label, value }: { label: string; value: string }) {
  return (
    <div className="flex items-center justify-between gap-4 rounded-lg border border-border/60 bg-surface/40 px-3 py-2">
      <span className="text-muted-foreground">{label}</span>
      <span className="font-medium text-foreground text-right">{value}</span>
    </div>
  );
}

function StatCard({ label, value }: { label: string; value: string }) {
  return (
    <div className="rounded-xl border border-border/60 bg-surface/50 p-3">
      <div className="text-[11px] uppercase tracking-wider text-muted-foreground">{label}</div>
      <div className="mt-1 text-sm font-medium text-foreground break-words">{value}</div>
    </div>
  );
}

function formatDate(timestamp: number) {
  if (!timestamp) return "Not available";
  return new Intl.DateTimeFormat([], {
    dateStyle: "medium",
    timeStyle: "short",
  }).format(new Date(timestamp));
}
