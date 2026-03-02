export const FIELD_NAMES = {
  NAME: 'name',
  EMAIL: 'email',
  PASSWORD: 'password',
  NEW_PASSWORD: 'newPassword',
  CONFIRM_PASSWORD: 'confirmPassword',
  USER_ROLE: 'role',
} as const;

export const LABELS = {
  NAME: 'Full Name',
  EMAIL: 'Email',
  PASSWORD: 'Password',
  NEW_PASSWORD: 'New Password',
  CONFIRM_PASSWORD: 'Confirm Password',
  USER_ROLE: 'User Role',
} as const;

export const REGEX = {
  NAME: /^[A-Za-z\s]+$/,
  EMAIL: /^[^\s@]+@[^\s@]+\.[^\s@]+$/,
  STRONG_PASSWORD: /^(?=.*[a-z])(?=.*[A-Z])(?=.*\d)(?=.*[\W_]).+$/,
  PHONE: /^\+?\d{10,14}$/,
  USERNAME: /^\w+$/

};
