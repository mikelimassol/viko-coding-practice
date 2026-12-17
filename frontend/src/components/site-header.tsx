import Link from "next/link";

export function SiteHeader() {
  return (
    <header className="border-b border-line bg-white">
      <div className="mx-auto flex max-w-5xl items-center gap-8 px-6 py-4">
        <span className="font-semibold">Viko Coding Practice</span>
        <nav aria-label="Main">
          <Link href="/" className="text-accent hover:underline">
            Problems
          </Link>
        </nav>
      </div>
    </header>
  );
}
