import { Link } from "react-router-dom";
import { ArrowRight, CheckCircle2, MapPin, ShieldCheck } from "lucide-react";
import { Button, Card, CardContent } from "@/components/ui";
import { useAuth } from "@/modules/auth/AuthContext";

export function CitizenHomePage() {
  const { isAuthenticated } = useAuth();

  return (
    <div className="space-y-10">
      <section className="bg-surface border border-violet-border rounded-2xl p-8 lg:p-12 shadow-card">
        <div className="max-w-2xl space-y-4">
          <span className="inline-flex items-center px-3 py-1 rounded-full text-xs font-semibold bg-primary-soft text-primary">
            Empowering Cities. Connecting Communities.
          </span>
          <h1 className="text-3xl lg:text-4xl font-bold text-ink tracking-tight">
            Report civic issues and track municipal resolution transparently.
          </h1>
          <p className="text-base text-ink-secondary leading-relaxed">
            UrbanPulse connects residents directly with Sanitation, Water Supply, Road
            Maintenance, Electrical, and Public Health departments with end-to-end accountability.
          </p>
          <div className="flex flex-wrap gap-3 pt-2">
            <Link to={isAuthenticated ? "/portal/complaints/new" : "/register"}>
              <Button size="lg">
                Report an Issue
                <ArrowRight className="h-4 w-4" />
              </Button>
            </Link>
            <Link to={isAuthenticated ? "/portal/dashboard" : "/login"}>
              <Button size="lg" variant="outline">
                {isAuthenticated ? "My Citizen Dashboard" : "Sign In to Track"}
              </Button>
            </Link>
          </div>
        </div>
      </section>

      <section className="grid grid-cols-1 md:grid-cols-3 gap-5">
        <Card>
          <CardContent className="space-y-2">
            <div className="w-10 h-10 rounded-xl bg-primary-soft text-primary flex items-center justify-center">
              <MapPin className="h-5 w-5" />
            </div>
            <h3 className="font-semibold text-ink">Geo-Tagged Reporting</h3>
            <p className="text-sm text-ink-secondary">
              Pinpoint exact street locations and attach photo evidence for faster field dispatch.
            </p>
          </CardContent>
        </Card>
        <Card>
          <CardContent className="space-y-2">
            <div className="w-10 h-10 rounded-xl bg-primary-soft text-primary flex items-center justify-center">
              <CheckCircle2 className="h-5 w-5" />
            </div>
            <h3 className="font-semibold text-ink">7-Stage Lifecycle</h3>
            <p className="text-sm text-ink-secondary">
              Follow every step from submission and assignment to field resolution and verification.
            </p>
          </CardContent>
        </Card>
        <Card>
          <CardContent className="space-y-2">
            <div className="w-10 h-10 rounded-xl bg-primary-soft text-primary flex items-center justify-center">
              <ShieldCheck className="h-5 w-5" />
            </div>
            <h3 className="font-semibold text-ink">Citizen Feedback Loop</h3>
            <p className="text-sm text-ink-secondary">
              Rate completed work or reopen unresolved issues with full municipal audit visibility.
            </p>
          </CardContent>
        </Card>
      </section>
    </div>
  );
}
