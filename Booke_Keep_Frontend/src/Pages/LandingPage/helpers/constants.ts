const LANDING_PAGE_CONFIG = [
  {
    title: 'Automate Your Finances',
    subtitle: 'Smarter Bookkeeping Starts Here',
    details:
      'Experience seamless automation as BookeepAi simplifies your accounting process—from document uploads to complete invoice generation, all powered by AI.',
  },
  {
    title: 'Welcome to BookeepAi',
    subtitle: 'Your personal bookkeeping assistant',
    details:
      'Let AI Handle the Details — You Focus on Your Business. No more manual entry. Our AI-powered invoice generator automatically extracts data from your uploaded files and fills out invoice fields for you—saving time and reducing errors.',
  },
  {
    title: 'Secure',
    subtitle: 'And Fast',
    details: 'Built with security in mind.',
  },
  {
    title: 'Scalable',
    subtitle: 'Future Ready',
    details: 'Supports your growth.',
  },
];

const AUTH_FORM_TYPE = {
  LOGIN: 'LOGIN',
  SIGNUP: 'SIGNUP',
  FORGOT_PASSWORD: 'FORGOT_PASSWORD',
  VERIFY_EMAIL: 'VERIFY_EMAIL',
  RESET_PASSWORD: 'RESET_PASSWORD',
};
type AuthFormType = (typeof AUTH_FORM_TYPE)[keyof typeof AUTH_FORM_TYPE];
export { LANDING_PAGE_CONFIG, AUTH_FORM_TYPE };
export type { AuthFormType };
