export type ValidationResult = { valid: boolean; message?: string };

export const ok = (): ValidationResult => ({ valid: true });
export const bad = (message: string): ValidationResult => ({ valid: false, message });

export function validateFullName(name: string): ValidationResult {
  if (!name.trim()) return bad("Full name is required");
  if (name.trim().length < 3) return bad("Must be at least 3 characters");
  if (!/^[A-Za-z\s]+$/.test(name)) return bad("Only alphabets and spaces allowed");
  return ok();
}

export function validateGmail(email: string): ValidationResult {
  if (!email.trim()) return bad("Email is required");
  if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email)) return bad("Enter a valid email");
  if (!/@gmail\.com$/i.test(email)) return bad("Must be a @gmail.com address");
  return ok();
}

export function validateSignupPassword(pw: string): ValidationResult {
  if (!pw) return bad("Password is required");
  if (pw.length < 8) return bad("Minimum 8 characters");
  if (pw.length > 20) return bad("Maximum 20 characters");
  if (!/[A-Z]/.test(pw)) return bad("Add one uppercase letter");
  if (!/[a-z]/.test(pw)) return bad("Add one lowercase letter");
  if (!/[0-9]/.test(pw)) return bad("Add one number");
  if (!/[^A-Za-z0-9]/.test(pw)) return bad("Add one special character");
  return ok();
}

export function validateLoginPassword(pw: string): ValidationResult {
  if (!pw) return bad("Password is required");
  if (pw.length < 8) return bad("Minimum 8 characters");
  return ok();
}

export function validateConfirmPassword(pw: string, confirm: string): ValidationResult {
  if (!confirm) return bad("Please confirm your password");
  if (pw !== confirm) return bad("Passwords do not match");
  return ok();
}
