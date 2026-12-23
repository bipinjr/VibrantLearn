"use client";

import Link from "next/link";
import { startTransition, useEffect } from "react";
import { useRouter } from "next/navigation";
import { Wordmark } from "@/components/brand/Wordmark";

/** Something failed while loading a page (usually the database). Same look as the 404 page. */
export default function ErrorPage({ error, reset }: { error: Error & { digest?: string }; reset: () => void }) {
  const router = useRouter();
  useEffect(() => {
    console.error(error);
  }, [error]);

  function again() {
    startTransition(() => {
      router.refresh(); // reset() alone would re-render the same failed server result
      reset();
    });
  }

  return (
    <main id="main" className="mx-auto flex min-h-dvh max-w-3xl flex-col px-4 py-6 sm:px-8">
      <title>Something failed | VibrantLearn</title>
      <Wordmark height={22} />
      <div role="alert" className="flex flex-1 flex-col justify-center py-16">
        <h1 className="font-display text-5xl font-bold sm:text-6xl">This page didn&rsquo;t load.</h1>
        <p className="mt-4 max-w-lg text-lg text-muted">Something failed on our side. Try again in a minute.</p>
        <ul className="mt-8 flex flex-wrap gap-3">
          <li>
            <button type="button" className="btn btn-primary" onClick={again}>Try again</button>
          </li>
          <li>
            <Link href="/" className="btn btn-secondary">VibrantLearn home</Link>
          </li>
        </ul>
      </div>
    </main>
  );
}
