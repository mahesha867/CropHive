import { useState } from "react";
import { useForm } from "react-hook-form";
import { z } from "zod";
import { apiFetch } from "../lib/api";
import { useAuth } from "../context/AuthContext";
import { useLanguage } from "../context/LanguageContext";

const loginSchema = z.object({
  username: z.string().min(3, "Username must be at least 3 characters"),
  password: z.string().min(6, "Password must be at least 6 characters"),
});

const registerSchema = z.object({
  username: z.string().min(3, "Username must be at least 3 characters"),
  email: z.string().email("Enter a valid email").or(z.literal("")),
  phone: z.string().min(10, "Enter a valid phone number"),
  password: z.string().min(8, "Password must be at least 8 characters"),
  role: z.enum(["BUYER", "FARMER", "FPO_MANAGER", "TRANSPORTER"]),
  preferred_language: z.enum(["en", "ta", "hi"]),
});

type LoginValues = z.infer<typeof loginSchema>;
type RegisterValues = z.infer<typeof registerSchema>;

export function AuthPage() {
  const { login } = useAuth();
  const { t } = useLanguage();
  const [mode, setMode] = useState<"login" | "register">("login");
  const [serverError, setServerError] = useState<string | null>(null);
  const [successMessage, setSuccessMessage] = useState<string | null>(null);

  const loginForm = useForm<LoginValues>({
    defaultValues: { username: "", password: "" },
  });

  const registerForm = useForm<RegisterValues>({
    defaultValues: {
      username: "",
      email: "",
      phone: "",
      password: "",
      role: "BUYER",
      preferred_language: "en",
    },
  });

  const handleLogin = async (values: LoginValues) => {
    setServerError(null);
    const parsed = loginSchema.safeParse(values);
    if (!parsed.success) {
      setServerError(parsed.error.issues[0]?.message ?? "Invalid input");
      return;
    }
    try {
      await login(parsed.data.username, parsed.data.password);
    } catch (err) {
      setServerError(err instanceof Error ? err.message : "Login failed");
    }
  };

  const handleRegister = async (values: RegisterValues) => {
    setServerError(null);
    setSuccessMessage(null);
    const parsed = registerSchema.safeParse(values);
    if (!parsed.success) {
      setServerError(parsed.error.issues[0]?.message ?? "Invalid input");
      return;
    }
    try {
      await apiFetch("/auth/register/", {
        method: "POST",
        body: JSON.stringify(parsed.data),
      });
      setSuccessMessage("Account created. Signing you in...");
      await login(parsed.data.username, parsed.data.password);
    } catch (err) {
      setServerError(err instanceof Error ? err.message : "Registration failed");
    }
  };

  return (
    <div className="mx-auto max-w-md glass-panel rounded-2xl p-6 shadow-xs">
      <div className="flex gap-2 border-b border-[#D4E4D9] pb-3">
        <button
          type="button"
          onClick={() => {
            setMode("login");
            setServerError(null);
          }}
          className={`rounded-lg px-4 py-2 text-sm font-medium ${
            mode === "login"
              ? "bg-[#2D6A4F] text-[#FFFFFF]"
              : "bg-[#EAF2EC] text-[#133C29]"
          }`}
        >
          {t.signIn}
        </button>
        <button
          type="button"
          onClick={() => {
            setMode("register");
            setServerError(null);
          }}
          className={`rounded-lg px-4 py-2 text-sm font-medium ${
            mode === "register"
              ? "bg-[#2D6A4F] text-[#FFFFFF]"
              : "bg-[#EAF2EC] text-[#133C29]"
          }`}
        >
          {t.register}
        </button>
      </div>

      {serverError && (
        <div className="mt-4 rounded-lg border border-red-200 bg-red-50 p-3 text-xs text-red-800">
          {serverError}
        </div>
      )}
      {successMessage && (
        <div className="mt-4 rounded-lg border border-emerald-200 bg-emerald-50 p-3 text-xs text-emerald-800">
          {successMessage}
        </div>
      )}

      {mode === "login" ? (
        <form
          onSubmit={loginForm.handleSubmit(handleLogin)}
          className="mt-4 space-y-4"
        >
          <div>
            <label className="block text-xs font-medium text-[#5C665E]">
              {t.username}
            </label>
            <input
              {...loginForm.register("username")}
              className="mt-1 w-full rounded-lg border border-[#D4D0C5] px-3 py-2 text-sm"
              placeholder="e.g. ravi_farmer"
            />
          </div>
          <div>
            <label className="block text-xs font-medium text-[#5C665E]">
              {t.password}
            </label>
            <input
              type="password"
              {...loginForm.register("password")}
              className="mt-1 w-full rounded-lg border border-[#D4D0C5] px-3 py-2 text-sm"
            />
          </div>
          <button
            type="submit"
            disabled={loginForm.formState.isSubmitting}
            className="w-full rounded-lg bg-[#133C29] px-4 py-3 text-sm font-semibold text-[#FFFFFF] hover:bg-[#2D6A4F] disabled:opacity-60"
          >
            {loginForm.formState.isSubmitting ? t.signingIn : t.signIn}
          </button>
        </form>
      ) : (
        <form
          onSubmit={registerForm.handleSubmit(handleRegister)}
          className="mt-4 space-y-3"
        >
          <div>
            <label className="block text-xs font-medium text-[#5C665E]">
              {t.username}
            </label>
            <input
              {...registerForm.register("username")}
              className="mt-1 w-full rounded-lg border border-[#D4D0C5] px-3 py-2 text-sm"
            />
          </div>
          <div className="grid grid-cols-2 gap-3">
            <div>
              <label className="block text-xs font-medium text-[#5C665E]">
                {t.roleLabel}
              </label>
              <select
                {...registerForm.register("role")}
                className="mt-1 w-full rounded-lg border border-[#D4D0C5] px-3 py-2 text-sm"
              >
                <option value="BUYER">Buyer</option>
                <option value="FARMER">Farmer</option>
                <option value="FPO_MANAGER">FPO Manager</option>
                <option value="TRANSPORTER">Transporter</option>
              </select>
            </div>
            <div>
              <label className="block text-xs font-medium text-[#5C665E]">
                {t.languageLabel}
              </label>
              <select
                {...registerForm.register("preferred_language")}
                className="mt-1 w-full rounded-lg border border-[#D4D0C5] px-3 py-2 text-sm"
              >
                <option value="en">English</option>
                <option value="ta">Tamil (தமிழ்)</option>
                <option value="hi">Hindi (हिन्दी)</option>
              </select>
            </div>
          </div>
          <div>
            <label className="block text-xs font-medium text-[#5C665E]">
              {t.phoneLabel}
            </label>
            <input
              {...registerForm.register("phone")}
              className="mt-1 w-full rounded-lg border border-[#D4D0C5] px-3 py-2 text-sm"
            />
          </div>
          <div>
            <label className="block text-xs font-medium text-[#5C665E]">
              {t.emailOptional}
            </label>
            <input
              type="email"
              {...registerForm.register("email")}
              className="mt-1 w-full rounded-lg border border-[#D4D0C5] px-3 py-2 text-sm"
            />
          </div>
          <div>
            <label className="block text-xs font-medium text-[#5C665E]">
              {t.password}
            </label>
            <input
              type="password"
              {...registerForm.register("password")}
              className="mt-1 w-full rounded-lg border border-[#D4D0C5] px-3 py-2 text-sm"
            />
          </div>
          <button
            type="submit"
            disabled={registerForm.formState.isSubmitting}
            className="w-full rounded-lg bg-[#133C29] px-4 py-3 text-sm font-semibold text-[#FFFFFF] hover:bg-[#2D6A4F] disabled:opacity-60"
          >
            {registerForm.formState.isSubmitting
              ? t.creatingAccount
              : t.createAccount}
          </button>
        </form>
      )}
    </div>
  );
}
