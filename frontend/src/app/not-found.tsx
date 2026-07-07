import Link from "next/link";
import { Button } from "@/components/ui/button";
import { routes } from "@/config";

export default function NotFound() {
  return (
    <div className="flex min-h-screen flex-col items-center justify-center">
      <div className="container flex max-w-md flex-col items-center text-center">
        <div className="flex h-24 w-24 items-center justify-center rounded-full bg-muted">
          <span className="text-4xl font-bold text-muted-foreground">404</span>
        </div>
        <h1 className="mt-6 text-2xl font-bold">Page not found</h1>
        <p className="mt-2 text-muted-foreground">
          The page you're looking for doesn't exist or has been moved. Let's get you back on track.
        </p>
        <div className="mt-8 flex gap-4">
          <Link href={routes.home}>
            <Button>Go home</Button>
          </Link>
          <Link href={routes.feed}>
            <Button variant="outline">Go to feed</Button>
          </Link>
        </div>
      </div>
    </div>
  );
}
