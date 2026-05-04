import "@/styles/globals.css";
import { type Metadata } from "next";

export const metadata: Metadata = {
  title: {
    default: "Увинские кренделя — Хлебобулочные изделия с 1964 года",
    template: "%s | Увинские кренделя",
  },
  description: "Свежая выпечка каждый день. Более 80 видов хлебобулочных и кондитерских изделий. Натуральные ингредиенты, проверенные рецепты.",
  icons: { icon: "/logo.png" },
  openGraph: { type: "website", locale: "ru_RU", siteName: "Увинские кренделя" },
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="ru">
      <head>
        <link rel="preconnect" href="https://fonts.googleapis.com" />
        <link rel="preconnect" href="https://fonts.gstatic.com" crossOrigin="anonymous" />
        <link href="https://fonts.googleapis.com/css2?family=Playfair+Display:ital,wght@0,400;0,500;0,600;0,700;1,400;1,500&family=Raleway:wght@300;400;500;600;700&display=swap" rel="stylesheet" />
      </head>
      <body className="min-h-screen font-body text-gray-900 bg-[#FDFCFA] antialiased">
        {children}
      </body>
    </html>
  );
}
