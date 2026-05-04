import { clsx, type ClassValue } from "clsx";
import { twMerge } from "tailwind-merge";

export function cn(...inputs: ClassValue[]) { return twMerge(clsx(inputs)); }

export function formatPrice(amount: number, currency = "RUB") {
  return new Intl.NumberFormat("ru-RU", { style:"currency", currency, minimumFractionDigits:0, maximumFractionDigits:0 }).format(amount);
}

export function formatDate(d: string) {
  return new Date(d).toLocaleDateString("ru-RU", { day:"numeric", month:"long", year:"numeric" });
}

export function slugify(text: string): string {
  const map: Record<string,string> = {а:"a",б:"b",в:"v",г:"g",д:"d",е:"e",ё:"yo",ж:"zh",з:"z",и:"i",й:"y",к:"k",л:"l",м:"m",н:"n",о:"o",п:"p",р:"r",с:"s",т:"t",у:"u",ф:"f",х:"kh",ц:"ts",ч:"ch",ш:"sh",щ:"shch",ъ:"",ы:"y",ь:"",э:"e",ю:"yu",я:"ya"};
  return text.toLowerCase().split("").map(c => map[c] || c).join("").replace(/[^a-z0-9]+/g, "-").replace(/^-|-$/g, "");
}
