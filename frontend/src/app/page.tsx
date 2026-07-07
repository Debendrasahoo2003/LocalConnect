"use client";

import Link from "next/link";
import { ArrowRight, CheckCircle2, Users, MapPin, ShoppingBag, Shield, MessageSquare, Calendar } from "lucide-react";
import { Button } from "@/components/ui/button";
import { routes } from "@/config";

const features = [
  {
    title: "Neighborhood Feed",
    description: "Stay updated with what's happening in your neighborhood. Posts, events, and alerts from your community.",
    icon: Users,
  },
  {
    title: "Local Marketplace",
    description: "Buy, sell, or give away items to your neighbors. Find great deals close to home.",
    icon: ShoppingBag,
  },
  {
    title: "Community Events",
    description: "Discover and create local events. From block parties to volunteer meetups.",
    icon: Calendar,
  },
  {
    title: "Safety Alerts",
    description: "Get real-time safety alerts from your neighborhood. Stay informed and stay safe.",
    icon: Shield,
  },
  {
    title: "Neighborhood Map",
    description: "Explore your area with interactive maps. Find businesses, parks, and community spots.",
    icon: MapPin,
  },
  {
    title: "Direct Messaging",
    description: "Chat with neighbors, organize playdates, coordinate volunteer efforts, and more.",
    icon: MessageSquare,
  },
];

const steps = [
  "Create your profile",
  "Join your neighborhood",
  "Connect with neighbors",
  "Share & discover local content",
];

export default function HomePage() {
  return (
    <div className="flex min-h-screen flex-col">
      <header className="fixed inset-x-0 top-0 z-50 border-b bg-background/80 backdrop-blur-sm">
        <div className="container flex h-16 items-center justify-between">
          <div className="flex items-center gap-2">
            <div className="flex h-8 w-8 items-center justify-center rounded-lg bg-primary">
              <span className="text-sm font-bold text-primary-foreground">LC</span>
            </div>
            <span className="text-lg font-bold">LocalConnect</span>
          </div>
          <nav className="flex items-center gap-4">
            <Link href={routes.login}>
              <Button variant="ghost">Log in</Button>
            </Link>
            <Link href={routes.signup}>
              <Button>Sign up</Button>
            </Link>
          </nav>
        </div>
      </header>

      <main className="flex-1">
        <section className="relative overflow-hidden pt-24 pb-20 lg:pt-32 lg:pb-28">
          <div className="absolute inset-0 bg-grid opacity-[0.03] dark:opacity-[0.05]" />
          <div className="container relative">
            <div className="mx-auto max-w-4xl text-center">
              <div className="mb-6 inline-flex items-center rounded-full border bg-muted px-4 py-1.5 text-sm">
                <span className="text-muted-foreground">Connect with your community</span>
              </div>
              <h1 className="text-4xl font-bold tracking-tight sm:text-5xl md:text-6xl lg:text-7xl">
                Your{" "}
                <span className="text-gradient">Neighborhood</span>
                <br />
                Connected
              </h1>
              <p className="mx-auto mt-6 max-w-2xl text-lg text-muted-foreground sm:text-xl">
                LocalConnect brings your community together. Share news, discover local businesses,
                find events, and stay safe with real-time neighborhood alerts.
              </p>
              <div className="mt-8 flex flex-col items-center justify-center gap-4 sm:flex-row">
                <Link href={routes.signup}>
                  <Button size="lg" className="gap-2 text-base">
                    Get Started{" "}
                    <ArrowRight className="h-4 w-4" />
                  </Button>
                </Link>
                <Link href={routes.login}>
                  <Button variant="outline" size="lg" className="text-base">
                    I already have an account
                  </Button>
                </Link>
              </div>
            </div>
          </div>
        </section>

        <section className="border-t py-20">
          <div className="container">
            <div className="mx-auto max-w-4xl text-center">
              <h2 className="text-3xl font-bold tracking-tight sm:text-4xl">
                Everything your community needs
              </h2>
              <p className="mt-4 text-lg text-muted-foreground">
                One platform to connect, share, and engage with your local community.
              </p>
            </div>
            <div className="mt-16 grid gap-8 sm:grid-cols-2 lg:grid-cols-3">
              {features.map((feature) => (
                <div
                  key={feature.title}
                  className="group rounded-xl border bg-card p-6 transition-shadow hover:shadow-md"
                >
                  <div className="flex h-12 w-12 items-center justify-center rounded-lg bg-primary/10 text-primary">
                    <feature.icon className="h-6 w-6" />
                  </div>
                  <h3 className="mt-4 text-lg font-semibold">{feature.title}</h3>
                  <p className="mt-2 text-sm text-muted-foreground">
                    {feature.description}
                  </p>
                </div>
              ))}
            </div>
          </div>
        </section>

        <section className="border-t bg-muted/50 py-20">
          <div className="container">
            <div className="mx-auto max-w-4xl">
              <div className="grid gap-12 lg:grid-cols-2 lg:gap-16">
                <div>
                  <h2 className="text-3xl font-bold tracking-tight sm:text-4xl">
                    Get started in minutes
                  </h2>
                  <p className="mt-4 text-lg text-muted-foreground">
                    Joining your local community is easy. Follow these simple steps to get connected.
                  </p>
                  <ul className="mt-8 space-y-4">
                    {steps.map((step, index) => (
                      <li key={step} className="flex items-start gap-3">
                        <CheckCircle2 className="mt-0.5 h-5 w-5 shrink-0 text-primary" />
                        <span className="text-muted-foreground">
                          <span className="font-medium text-foreground">Step {index + 1}:</span>{" "}
                          {step}
                        </span>
                      </li>
                    ))}
                  </ul>
                </div>
                <div className="flex items-center justify-center">
                  <div className="relative">
                    <div className="flex h-64 w-64 items-center justify-center rounded-2xl border bg-card shadow-xl sm:h-80 sm:w-80">
                      <div className="text-center">
                        <Users className="mx-auto h-16 w-16 text-primary" />
                        <p className="mt-4 text-lg font-semibold">Join Your Community</p>
                        <p className="text-sm text-muted-foreground">
                          Connect with neighbors near you
                        </p>
                      </div>
                    </div>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </section>

        <section className="border-t py-20">
          <div className="container">
            <div className="mx-auto max-w-3xl text-center">
              <h2 className="text-3xl font-bold tracking-tight sm:text-4xl">
                Ready to join your community?
              </h2>
              <p className="mt-4 text-lg text-muted-foreground">
                Connect with your neighbors and discover what's happening around you.
              </p>
              <div className="mt-8 flex flex-col items-center justify-center gap-4 sm:flex-row">
                <Link href={routes.signup}>
                  <Button size="lg" className="gap-2 text-base">
                    Create your account{" "}
                    <ArrowRight className="h-4 w-4" />
                  </Button>
                </Link>
              </div>
            </div>
          </div>
        </section>
      </main>

      <footer className="border-t py-8">
        <div className="container">
          <div className="flex flex-col items-center justify-between gap-4 sm:flex-row">
            <div className="flex items-center gap-2">
              <div className="flex h-6 w-6 items-center justify-center rounded bg-primary">
                <span className="text-[10px] font-bold text-primary-foreground">LC</span>
              </div>
              <span className="text-sm font-medium">LocalConnect</span>
            </div>
            <nav className="flex gap-6 text-sm text-muted-foreground">
              <Link href="/about" className="hover:text-foreground">About</Link>
              <Link href="/privacy" className="hover:text-foreground">Privacy</Link>
              <Link href="/terms" className="hover:text-foreground">Terms</Link>
              <Link href="/help" className="hover:text-foreground">Help</Link>
            </nav>
            <p className="text-sm text-muted-foreground">
              &copy; {new Date().getFullYear()} LocalConnect. All rights reserved.
            </p>
          </div>
        </div>
      </footer>
    </div>
  );
}
