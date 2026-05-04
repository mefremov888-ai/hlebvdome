import { type Metadata } from "next";
export const metadata: Metadata = { title: "Производство", description: "Как мы печём хлеб" };
export default function Page() {
  return (
    <main className="min-h-screen">
      <div className="max-w-4xl mx-auto px-6 py-20">
        <h1 className="font-display text-4xl mb-6">Производство</h1>
        <p className="text-gray-500">Как мы печём хлеб</p>
        <p className="text-sm text-gray-300 mt-4">Страница будет реализована через Claude Code</p>
      </div>
    </main>
  );
}
