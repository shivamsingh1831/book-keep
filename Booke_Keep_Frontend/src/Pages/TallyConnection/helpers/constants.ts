import { PARSE } from '../../../Shared/Constants';

export interface ParsedCompanyNode {
  nameAttr: string | null;
  startingFrom: string | null;
  guid: string | null;
}

export function parseCompanyNode(node: Element): ParsedCompanyNode {
  const getTagTextContent = (tagName: string): string | null =>
    node.getElementsByTagName(tagName)[0]?.textContent?.trim() ?? null;

  return {
    nameAttr: node.getAttribute(PARSE.NAME),
    startingFrom: getTagTextContent(PARSE.FROM),
    guid: getTagTextContent(PARSE.GUID),
  };
}

export const parseCompanyXML = (xmlString: string) => {
  const parser = new DOMParser();
  const xmlDoc = parser.parseFromString(xmlString, 'text/xml');
  
  const companyNodes = Array.from(xmlDoc.getElementsByTagName(PARSE.COMPANY));

  return companyNodes
    .map((node) => {
      const nameAttr = node.getAttribute(PARSE.NAME);
      const startingFrom = node
        .getElementsByTagName(PARSE.FROM)[0]
        ?.textContent?.trim();
      const guid = node
        .getElementsByTagName(PARSE.GUID)[0]
        ?.textContent?.trim();

      if (!nameAttr) return null;

      return {
        name: nameAttr,
        startingFrom,
        guid,
      };
    })
    .filter((company) => company !== null); 
};
