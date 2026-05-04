import Link from "next/link";
export default function NotFound() {
  return (
    <div className="min-h-screen flex flex-col items-center justify-center bg-[#FDFCFA] px-6">
      <p className="font-display text-8xl text-[#E8E2DA] mb-4">404</p>
      <h1 className="font-display text-3xl mb-2">Страница не найдена</h1>
      <p className="text-gray-500 mb-8 max-w-md text-center font-light">Возможно, она была удалена или адрес введён неверно.</p>
      <Link href="/" className="px-8 py-3 bg-[#C8943E] text-white text-xs font-semibold tracking-[2px] uppercase hover:bg-[#D4A854] transition-colors">
        На главную
      </Link>
    </div>
  );
}
