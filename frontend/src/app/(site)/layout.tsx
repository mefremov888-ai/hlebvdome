import { CartDrawer } from "@/components/ui/CartDrawer";
import { FloatingMessenger } from "@/components/ui/FloatingMessenger";

export default function SiteLayout({ children }: { children: React.ReactNode }) {
  return (
    <>
      {children}
      <CartDrawer />
      <FloatingMessenger />
    </>
  );
}
