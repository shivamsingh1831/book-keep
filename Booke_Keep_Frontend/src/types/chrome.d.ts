// Type definitions for Chrome Extension APIs
// This file provides TypeScript types for Chrome extension APIs used in the project

declare namespace chrome {
  namespace identity {
    interface WebAuthFlowOptions {
      url: string;
      interactive: boolean;
    }

    function launchWebAuthFlow(
      options: WebAuthFlowOptions,
      callback: (redirectUrl?: string) => void
    ): void;

    function getRedirectURL(path?: string): string;
  }

  namespace runtime {
    const id: string | undefined;
    const lastError: { message: string } | undefined;

    function sendMessage(
      message: any,
      responseCallback?: (response: any) => void
    ): void;
  }

  namespace tabs {
    interface CreateProperties {
      url: string;
    }

    function create(
      createProperties: CreateProperties,
      callback?: (tab: any) => void
    ): void;
  }

  namespace action {
    interface OnClickedEvent {
      addListener(callback: () => void): void;
    }

    const onClicked: OnClickedEvent;
  }
}
