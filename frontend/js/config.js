/**
 * Frontend configuration — edit these values after setting up Supabase.
 * These values are safe to expose client-side (anon key has restricted access).
 */
const CONFIG = {
  // Supabase project settings
  // Found in: Supabase Dashboard → Settings → API
  SUPABASE_URL: "https://zowpxreacdfuncpzyaeo.supabase.co",
  SUPABASE_ANON_KEY: "sb_publishable_fzlIXIwq-4sURPYj_Hlntw_gFtb8dpl",

  // Backend API URL
  API_BASE_URL: "http://localhost:8000/api/v1",

  // Redirect after successful login
  AFTER_LOGIN_REDIRECT: "/dashboard.html",
};
