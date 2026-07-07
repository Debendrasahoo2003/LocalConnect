import type { Metadata } from "next";
import { MainLayoutWrapper } from "./main-layout-wrapper";

export const metadata: Metadata = {
  title: {
    default: "Home | LocalConnect",
    template: "%s | LocalConnect",
  },
  description: "Connect with your neighborhood community",
};

export default function MainLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return <MainLayoutWrapper>{children}</MainLayoutWrapper>;
}
