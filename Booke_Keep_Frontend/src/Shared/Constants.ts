const STRING: string = 'Test';
export { STRING };
const TOAST_CONFIG = {
  LIMIT: 3,
  TIME_TO_SHOW: 1000,
  TIME_TO_SHOW_WITH_DELAY: 2000,
};

const ROUTES = {
  UPLOAD_INVOICE: '/upload',
  LISTING: '/listing',
  EDIT: '/edit',
  LOGIN: '/login',
  VERIFY_EMAIL: '/verify-email',
  REGISTER: '/register',
  ABOUT: '/about-us',
  RESET_PASSWORD: '/reset-password',
  INVOICES: '/invoices',
  LANDING_PAGE: '/',
  TALLY_SETUP: '/tally-setup',
  CHROME_EXTENSION: '/chrome-extension',
  BANK_STATS: '/bank-statement',
  BANK_NAME_LIST: '/bank-name-list',
  BANK_EDIT_PAGE: '/bank-edit',
};

const WILDCARD_ROUTES = {
  PUBLIC: ROUTES.LANDING_PAGE,
  PRIVATE: ROUTES.CHROME_EXTENSION,
};

const MainTitle = 'Bookeep AI';
const ROUTES_CONFIG = {
  HOMEPAGE: {
    path: ROUTES.UPLOAD_INVOICE,
    title: MainTitle,
  },
  LISTING: {
    path: ROUTES.LISTING,
    title: MainTitle,
  },
  EDIT: {
    path: ROUTES.EDIT,
    title: MainTitle,
  },
  LOGIN: {
    path: ROUTES.LOGIN,
    title: MainTitle,
  },
  VERIFY_EMAIL: {
    path: ROUTES.VERIFY_EMAIL,
    title: MainTitle,
  },
  RESET_PASSWORD: {
    path: ROUTES.RESET_PASSWORD,
    title: MainTitle,
  },
  REGISTER: {
    path: ROUTES.REGISTER,
    title: MainTitle,
  },
  ABOUT: {
    path: ROUTES.ABOUT,
    title: MainTitle,
  },
  INVOICES: {
    path: ROUTES.INVOICES,
    title: MainTitle,
  },
  LANDING_PAGE: {
    path: ROUTES.LANDING_PAGE,
    title: MainTitle,
  },
  TALLY_SETUP: {
    path: ROUTES.TALLY_SETUP,
    title: MainTitle,
  },
  CHROME_EXTENSION: {
    path: ROUTES.CHROME_EXTENSION,
    title: MainTitle,
  },
  BANK_STATS: {
    path: ROUTES.BANK_STATS,
    title: MainTitle,
  },
  BANK_NAME_LIST: {
    path: ROUTES.BANK_NAME_LIST,
    title: MainTitle,
  },
  BANK_EDIT_PAGE: {
    path: ROUTES.BANK_EDIT_PAGE,
    title: MainTitle,
  },
};

export const DATE_FORMATS = {
  DATE_TIME: 'D MMM YYYY h:mma',
  DATE: 'D MMM YYYY',
  TIME: 'h:mm a',
};

const MESSAGES = {
  NOTIFICATION: {
    FILE_TYPE_NOT_ALLOWED: 'File type not allowed',
    SOMETHING_WENT_WRONG: 'Something went wrong',
    APPROVED: 'Approved',
    REJECTED: 'Rejected',
    APPROVE: 'Approve',
    SAVED: 'Saved',
    INVOICE_ID_NOT_FOUND: 'Invoice ID not found',
    INVOICE_DELETED_SUCCESSFULLY: 'Invoice deleted successfully',
    INVOICE_PROCESSING_ERROR: (fileName: string) => {
      const fileInfo = fileName ? `: ${fileName}` : '';
      return `Unable to process file${fileInfo}, refer to the logs for further information.`;
    },
    INVOICE_DUPLICATE_ERROR: (invoiceNo: string) => {
      const fileInfo = invoiceNo ? `: ${invoiceNo}` : '';
      return `Unable to process the file due to a duplicate invoice${fileInfo}. Please refer to the existing entry.`;
    },
    INVOICE_EXPORT_TO_TALLY_FAILED:
      'Failed to export invoice to Tally. Please try again.',
    INVOICE_EXPORTED_TO_TALLY_SUCCESSFULLY:
      'Invoice exported to tally successfully',
    INVOICE_EXPORTED_TO_LOCAL_SUCCESSFULLY:
      'Invoice exported to local successfully',
    FAILED_TO_DOWNLOAD: 'Failed to download',
    LOG_IN_SUCCESS: 'Logged in successfully',
    LOG_IN_ERROR: 'Login failed',
    FORGET_PASSWORD_LINK_SEND_ERROR: 'Forget password link send failed',
    FORGET_PASSWORD_LINK_SEND_SUCCESS: 'Forget password link sent successfully',
    PASSWORD_CHANGED_SUCCESSFULLY: 'Password changed Successfully',
    PASSWORD_CHANGE_FAILED: 'Password change failed',
    RESEND_VERIFICATION_EMAIL_ERROR: 'Resend verification email failed',
    RESEND_VERIFICATION_EMAIL_SUCCESS: 'Verification email sent successfully',
    EMAIL_FOR_ALL_INVOICES: 'Email approved successfully',
    REGISTER_ERROR: 'Registration failed',
    LOG_OUT_SUCCESS: 'Logged out successfully',
    REGISTER_SUCCESS: 'Registered successfully',
    TALLY_FAILED: 'Tally failed to send.',
    NO_INVOICE_SELECTED: 'No invoice selected',
    UNKNOWN_ERROR: 'Unknown error',
    INVOICE_ADDED: 'Invoice successfully created in Tally',
    INVOICE_UPDATED: 'Invoice successfully updated in Tally',
    INVOICE_PROCESSED: 'Invoice processed in Tally, but no changes made',
    UPLOAD_FAILED: 'Upload failed. Please try again.',
    UPLOADED_SUCCESSFULLY: 'Files uploaded successfully!',
    EMAIL_NOT_APPROVED: 'Email is not approved',
    SAVE_EMAIL:
      'Should this email update apply to just this invoice or to all future invoices?',
    YES: 'All Invoices',
    NO: 'Just This One',
  },
  FILE_UPLOADER: {
    FILE_DATA_ERROR:
      'Error extracting data. Please go back and re-upload the image.',
    MESSAGE: 'Click or drag and drop a image here.',
  },
  COMPANY: {
    SELECT: 'Select Company Name',
  },
};
const SNACKBAR_CONFIG = {
  MAX_SNACK: 3,
  AUTOHIDE_DURATION: 3000,
};

const MODAL_MESSAGES = {
  DELETE_CONFIRMATION: 'Are you sure you want to delete this invoice?',
  EXPORT_CONFIRMATION: 'Are you sure you want to export this invoice to tally?',
  EXPORT_ALL_APPROVED_CONFIRMATION:
    'Are you sure you want to export all approved invoices to tally?',
  EXPORT_SELECTED_APPROVED_CONFIRMATION:
    'Are you sure you want to export selected approved invoices to tally?',
  EXPORT_ALL_APPROVED_TO_LOCAL_CONFIRMATION:
    'Are you sure you want to export all approved invoices to local?',
  EXPORT_SELECTED_APPROVED_TO_LOCAL_CONFIRMATION:
    'Are you sure you want to export selected invoices to local?',
  DOWNLOAD_CONFIRMATION:
    'Are you sure you want to export this invoice to local?',
  DELETE_ALL_CONFIRMATION:
    'Are you sure you want to delete the selected invoices?',
  CANCLE_INVOICE_CONFIRMATION: 'Are you sure you want to cancel this invoice?',
  EDIT_INVOICE_CONFIRMATION: 'Are you sure you want to discard changes?',
  LOGOUT_CONFIRMATION: 'Are you sure you want to log out?',
};

const INVOICE_STATUS = {
  APPROVED: 'Approved',
  PENDING: 'Pending',
};
const BUTTON_TEXT = {
  GO_TO_LOGIN: 'Go to Login',
  SAVE: 'Save as Approved',
  PENDING: 'Save as Pending',
  REMEMBER_ME: 'Remember me',
  LOGIN: 'Login',
  REGISTER: 'Register',
  SIGN_UP: 'Sign Up',
  CLEAR: 'Clear',
  SEARCH: 'Search',
  DELETE: 'Delete',
  FORGOT_PASSWORD: 'Forgot Password',
  CANCEL: 'Cancel',
  SUBMIT: 'Submit',
  BACK_TO_LOGIN: 'Back to Login',
  SIGN_IN_WITH_GOOGLE: 'Sign in with Google',
  SIGN_UP_WITH_GOOGLE: 'Sign up with Google',
  RESEND_EMAIL: 'Resend Email',
  DONT_HAVE_ACCOUNT: "Don't have an account?",
  ALREADY_HAVE_ACCOUNT: 'Already have account? ',
  GET_STARTED: 'Get Started',
  APPROVE_ALL: 'Approve All',
  GO_BACK: 'Go Back',
  FILE: 'File',
  FOLDER: 'Folder',
  PREV: 'Prev',
  NEXT: 'Next',
  BACK: 'Back',
};
const CLASS_NAMES = {
  COMPLETED: 'completed',
  ACTIVE: 'active',
  SCORE_RED: 'score-red',
  SCORE_YELLOW: 'score-yellow',
  SCORE_GREEN: 'score-green',
  SCORE_NULL: 'score-null',
};

const INPUT_TYPE = {
  TEXT: 'text',
  NUMBER: 'number',
};

const LABELS = {
  FILE_FIELDS: 'File Fields',
  INVOICE: 'Invoice:',
};
type InputType = (typeof INPUT_TYPE)[keyof typeof INPUT_TYPE];
const CONFIDENCE_CONFIG = {
  DANGER: 0.5,
  WARNING: 0.7,
  CONFIDENCE_MULTIPLIER: 100,
};
const FILE_TYPES = {
  IMAGE: 'image',
  PDF: 'pdf',
  APPLICATION_PDF: 'application/pdf',
};
const INPUT = {
  INPUT_TYPE: {
    FILE: 'file',
  },
  INPUT_REGEX: {
    FILE: '.pdf,image/*',
    PDF: '.pdf',
  },
};
type ButtonType = 'button' | 'submit' | 'reset';
const BUTTON = {
  BUTTON_TYPE: {
    button: 'button' as ButtonType,
    submit: 'submit' as ButtonType,
    reset: 'reset' as ButtonType,
  },
};

export const EMAIL_NOT_VERIFIED = 'Email is not verified';

const STRINGS = {
  VERIFYING_YOUR_EMAIL: 'Verifying your email, please wait...',
  THE_VERIFICATION_LINK_MAY_HAVE_EXPIRED_OR_IS_INVALID:
    'The verification link may have expired or is invalid',
  VERIFICATION_FAILED: 'Verification Failed',
  EMAIL_VERIFIED_SUCCESSFULLY: 'Email Verified Successfully',
  YOU_CAN_NOW_LOG_IN_TO_YOUR_ACCOUNT: 'You can now log in to your account.',
  EMAIL_VERIFICATION_FAILED: 'Email verification failed',
  RESEND_VERIFICATION_LINK: 'Resend Verification Link',
  EMAIL_VERIIFICATION_SENT:
    "Please check your email for the verification link we've just sent.",
  INVOICES: 'Invoices',
  SELECT_OCR_TYPE: 'Select OCR Type',
  CHOOSE_OCR_TYPE: 'Choose OCR Type:',
  UPLOAD_FILE: 'Upload File',
  EMPTY_STRING: '',
  SPACE: ' ',
  COMMA: ',',
  DOT: '.',
  SLASH: '/',
  COLON: ':',
  SEMICOLON: ';',
  HYPHEN: '-',
  UNDERSCORE: '_',
  EQUAL: '=',
  MARK_AS_APPROVED: 'Mark as Approved',
  LOW_CONFIDENCE: 'Low Confidence',
  TOTAL_AMOUNT: 'Total Amount:',
  GRAND_TOTAL: 'Grand Amount:',
  TOTAL_TAX_AMOUNT: 'Total Tax Amount:',
  MISCELLANEOUS_AMOUNT: 'Miscellaneous Amount',
};
export const FORM_FIELDS_TYPES = {
  TEXT: 'text',
  EMAIL: 'email',
  PASSWORD: 'password',
  SELECT: 'select',
} as const;

const SOCIAL_LOGIN_TYPES = {
  GOOGLE_LOGIN: 'google-oauth2',
};

const VALIDATION_MESSAGES = {
  INVALID_NAME: 'Name can only contain letters and spaces',
  INVALID_EMAIL: 'Please enter a valid email address',
  INVALID_PASSWORD:
    'Password must contain at least one uppercase letter, one lowercase letter, one number, and one special character',
  INVALID_PHONE:
    'Phone number must be 10 to 14 digits and may start with a "+"',
  INVALID_USERNAME:
    'Username can only contain letters, numbers, and underscores',
  PASSWORD_MATCH: 'Passwords must match',
  CONFIRM_PASSWORD: 'Confirm your password',
};

const OCR_TYPE_VALUES = {
  Surya: 0,
  DocTr: 1,
} as const;
type OcrType = (typeof OCR_TYPE_VALUES)[keyof typeof OCR_TYPE_VALUES];

type ValidFieldFlags = Record<string, boolean>;
export type { ValidFieldFlags, InputType, OcrType };
export {
  OCR_TYPE_VALUES,
  VALIDATION_MESSAGES,
  STRINGS,
  FILE_TYPES,
  CONFIDENCE_CONFIG,
  SNACKBAR_CONFIG,
  BUTTON_TEXT,
  ROUTES,
  WILDCARD_ROUTES,
  ROUTES_CONFIG,
  MESSAGES,
  MODAL_MESSAGES,
  INPUT,
  BUTTON,
  INVOICE_STATUS,
  TOAST_CONFIG,
  INPUT_TYPE,
  SOCIAL_LOGIN_TYPES,
  LABELS,
  CLASS_NAMES,
};

export const CAROUSEL_FEATURES = {
  NO_AUTOPLAY: false,
  AUTOPLAY: true,
  AUTOPLAY_DELAY_MS: 3000,
  TRANSITION_SPEED_MS: 500,
  EMBLA_LOOP: true,
  EMBLA_ALIGN: 'start',
} as const;

export const UI_CONSTANTS = {
  LOGOUT: 'Logout',
  UPLOAD: 'Upload',
  INVOICE: 'Invoice',
  INVOICE_LIST: 'Invoice List',
  BANK_STATS_LIST: 'Bank Statement List',
  BANK_STATS: 'Bank Statement',
};

export const BRAND = {
  NAME: 'Bookeep',
  SUFFIX: 'AI',
};

export const WINDOW_EVENT = {
  POP_STATE: 'popstate',
} as const;

export const LOGIN_TYPE = {
  LOGIN: 0,
  GOOGLE_LOGIN: 1,
};
export const CONTENT_TYPE = {
  XML: 'application/xml',
  ZIP: 'application/zip',
  BLOB: 'blob',
  FILE_UPLOAD: 'folder-upload.zip',
} as const;

export const KEY = {
  ENTER: 'Enter',
  TAX_DETAIL: {
    AMOUNT_IN_WORD: 'taxAmountInWords',
    TOTAL_AMOUNT: 'totalTaxAmount',
  },
  VALUE: 'value',
};

export const DEFAULT_AUTH_STATE = {
  refresh: null,
  access: null,
  id: null,
};
export const FORM_KEYS = {
  FILE: 'file',
  FILE_TYPE: 'fileType',
  COMPANY: 'company',
};
export const CONNECTION_STATUS = {
  ERROR: 'error',
  SUCCESS: 'success',
} as const;

export const CONNECTION_MESSAGES = {
  FAILED: 'Connection Failed!',
  SUCCESS: 'Connection Successful',
};
export const CONNECTION_LABEL = {
  TALLY: 'Tally Connection Status:',
};
// constants/labels.ts

export const TALLY_LABELS = {
  IP: 'Tally IP',
  PORT: 'Port No',
  SAVE_BUTTON: 'Save',
  CONNECT_TALLY: 'Connect your Tally',
};

export const PARSE = {
  COMPANY: 'COMPANY',
  NAME: 'NAME',
  FROM: 'STARTINGFROM',
  GUID: 'GUID',
  TYPE: 'text/xml',
};
export const TALLY_ENVELOPE_TEMPLATE = `
<ENVELOPE>
  <HEADER>
    <VERSION>1</VERSION>
    <TALLYREQUEST>Export</TALLYREQUEST>
    <TYPE>Collection</TYPE>
    <ID>List of Companies</ID>
  </HEADER>
  <BODY>
    <DESC>
      <STATICVARIABLES>
        <SVEXPORTFORMAT>$$SysName:XML</SVEXPORTFORMAT>
      </STATICVARIABLES>
      <TDL>
        <TDLMESSAGE>
          <COLLECTION NAME="List of Companies">
            <TYPE>Company</TYPE>
            <FETCH>$$Name,GUID,StartingFrom,BooksBeginningFrom,BaseCurrency</FETCH>
          </COLLECTION>
        </TDLMESSAGE>
      </TDL>
    </DESC>
  </BODY>
</ENVELOPE>
`;

export const LABEL = {
  LOGIN: 'login',
} as const;

export const BASE_URL = 'http://';
export const TALLY_ENDPOINT = '/tally';

export const CLEAR = {
  TRUE: true,
  FALSE: false,
};
export const COMPANY_LABEL = {
  LIST: 'Company List',
};
export const SliderConfigData = [
  {
    title: 'Welcome',
    subtitle: 'To the Platform',
    details: 'This is a cool intro.',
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
export const TALLY_MESSAGES = {
  TALLY_REQUIRED: 'Tally IP is required',
  IP_FORMAT: 'Invalid IP address format',
  PORT: 'Port is required',
  PORT_LENGTH: ' Port number must be greater than 0',
  ENTER_IP: 'Enter Tally IP',
  ENTER_PORT: 'Enter Port No',
  TALLY_NAME: 'tallyIP',
  TALLY_PORT: 'portNo',
};

export const TALLY_TYPE = {
  TEXT: 'text',
  NUMBER: 'number',
};
export const REQUEST = {
  LOGIN: 'Please login',
  SESSION: 'Session expired',
};

export const ERROR = {
  FETCH: 'Session expired',
  PARSER: 'parsererror',
};

export const PARSER = {
  CREATED: 'CREATED',
  ALTERED: 'ALTERED',
  LINEERROR: 'LINEERROR',
  EXCEPTION: 'EXCEPTION',
} as const;

export const INVOICE = {
  SELECT: 'Select to Upload invoices',
  SELECT_FILE_FOLDER:
    'Click to select individual files or drag & drop files/folders',
  SELECT_FILE: 'Click to select individual files or drag & drop files',
  NOT_VALID: 'No valid files found in the dropped folders',
  UPLOAD: 'Upload',
  DELETE: 'Delete',
};
export const CURRENCY_CODES = {
  INR: 'INR',
};

export const FILE_PATH = {
  FULL_PATH: 'fullPath',
  RELATIVE_PATH: 'webkitRelativePath',
};

export const UPLOAD_CONFIG = {
  INVOICE: 'invoice',
  BANK_STATEMENT: 'bankStatement',
};
export const NUMBER = {
  ZERO: 0,
  ONE: 1,
  TWO: 2,
  THREE: 3,
  FOUR: 4,
};
