import { BASE_URL, TALLY_ENDPOINT } from '../../../../Shared/Constants';

export const buildTallyUrl = (ip: string, port: string): string => {
  return `${BASE_URL}${ip}:${port}${TALLY_ENDPOINT}`;
};
