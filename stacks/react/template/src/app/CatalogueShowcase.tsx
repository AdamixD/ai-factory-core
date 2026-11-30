import { InfoIcon, MoreHorizontalIcon, PlusIcon } from "lucide-react";
import type { ReactNode } from "react";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Checkbox } from "@/components/ui/checkbox";
import {
  Dialog,
  DialogClose,
  DialogContent,
  DialogDescription,
  DialogFooter,
  DialogHeader,
  DialogTitle,
  DialogTrigger,
} from "@/components/ui/dialog";
import {
  DropdownMenu,
  DropdownMenuContent,
  DropdownMenuItem,
  DropdownMenuSeparator,
  DropdownMenuTrigger,
} from "@/components/ui/dropdown-menu";
import { Field, FieldDescription, FieldError, FieldGroup, FieldLabel } from "@/components/ui/field";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "@/components/ui/select";
import { Separator } from "@/components/ui/separator";
import { Skeleton } from "@/components/ui/skeleton";
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from "@/components/ui/table";
import { Textarea } from "@/components/ui/textarea";
import { toast } from "@/components/ui/toast";
import { Tooltip, TooltipContent, TooltipTrigger } from "@/components/ui/tooltip";

// Every component of the UI catalogue in its main states, at /#catalogue. It is the page the
// end-to-end test scans in light and dark mode (ai-factory-core ADR-0032), and a quick visual
// reference while building screens. It composes the catalogue like any feature.

const phases = [
  { label: "A – Water phase", value: "A" },
  { label: "B – Oil phase", value: "B" },
  { label: "C – Cool-down", value: "C" },
];

function Section({ title, children }: { title: string; children: ReactNode }) {
  return (
    <section aria-labelledby={`showcase-${title}`} className="flex flex-col gap-3">
      <h2 id={`showcase-${title}`} className="text-base font-semibold">
        {title}
      </h2>
      {children}
    </section>
  );
}

export function CatalogueShowcase() {
  return (
    <Card className="w-full max-w-3xl">
      <CardHeader>
        <CardTitle>
          <h1 className="text-xl font-semibold">UI catalogue</h1>
        </CardTitle>
        <CardDescription>Every catalogue component in its main states.</CardDescription>
      </CardHeader>
      <CardContent className="flex flex-col gap-8">
        <Section title="Actions">
          <div className="flex flex-wrap items-center gap-2">
            <Button>Save</Button>
            <Button variant="outline">Export</Button>
            <Button variant="secondary">Duplicate</Button>
            <Button variant="ghost">Cancel</Button>
            <Button variant="destructive">Delete</Button>
            <Button variant="link">Details</Button>
            <Button size="sm">Small</Button>
            <Button size="lg">
              <PlusIcon data-icon="inline-start" />
              Large
            </Button>
            <Button disabled>Disabled</Button>
            <Tooltip>
              <TooltipTrigger render={<Button variant="outline" size="icon" aria-label="About limits" />}>
                <InfoIcon />
              </TooltipTrigger>
              <TooltipContent>Limits come from the raw material catalogue.</TooltipContent>
            </Tooltip>
          </div>
        </Section>

        <Section title="Status">
          <div className="flex flex-wrap gap-2">
            <Badge>Approved</Badge>
            <Badge variant="secondary">Within limit</Badge>
            <Badge variant="outline">Draft</Badge>
            <Badge variant="destructive">Over limit</Badge>
          </div>
        </Section>

        <Section title="Form">
          <FieldGroup>
            <Field>
              <FieldLabel htmlFor="showcase-name">INCI name</FieldLabel>
              <Input id="showcase-name" defaultValue="Niacinamide" />
              <FieldDescription>As on the supplier's specification.</FieldDescription>
            </Field>
            <Field>
              <FieldLabel htmlFor="showcase-phase">Phase</FieldLabel>
              <Select items={phases} defaultValue="A">
                <SelectTrigger id="showcase-phase" className="w-full">
                  <SelectValue />
                </SelectTrigger>
                <SelectContent>
                  {phases.map((phase) => (
                    <SelectItem key={phase.value} value={phase.value}>
                      {phase.label}
                    </SelectItem>
                  ))}
                </SelectContent>
              </Select>
            </Field>
            <Field data-invalid>
              <FieldLabel htmlFor="showcase-pct">Concentration (% w/w)</FieldLabel>
              <Input id="showcase-pct" defaultValue="7.00" aria-invalid aria-describedby="showcase-pct-error" />
              <FieldError id="showcase-pct-error">Niacinamide is limited to 5.00 %.</FieldError>
            </Field>
            <Field orientation="horizontal">
              <Checkbox id="showcase-allergen" defaultChecked />
              <Label htmlFor="showcase-allergen">Declare on the allergen list</Label>
            </Field>
            <Field>
              <FieldLabel htmlFor="showcase-notes">Notes</FieldLabel>
              <Textarea id="showcase-notes" placeholder="Visible to reviewers" />
            </Field>
          </FieldGroup>
        </Section>

        <Separator />

        <Section title="Data">
          <Table aria-label="Ingredients">
            <TableHeader>
              <TableRow>
                <TableHead>INCI name</TableHead>
                <TableHead className="text-right">% w/w</TableHead>
                <TableHead>Status</TableHead>
                <TableHead className="w-10">
                  <span className="sr-only">Actions</span>
                </TableHead>
              </TableRow>
            </TableHeader>
            <TableBody>
              <TableRow>
                <TableCell className="font-medium">Glycerin</TableCell>
                <TableCell className="text-right tabular-nums">5.00</TableCell>
                <TableCell>
                  <Badge variant="secondary">Within limit</Badge>
                </TableCell>
                <TableCell>
                  <DropdownMenu>
                    <DropdownMenuTrigger render={<Button variant="ghost" size="icon-sm" aria-label="Actions for Glycerin" />}>
                      <MoreHorizontalIcon />
                    </DropdownMenuTrigger>
                    <DropdownMenuContent align="end">
                      <DropdownMenuItem>Edit</DropdownMenuItem>
                      <DropdownMenuItem>Move to phase…</DropdownMenuItem>
                      <DropdownMenuSeparator />
                      <DropdownMenuItem variant="destructive">Remove</DropdownMenuItem>
                    </DropdownMenuContent>
                  </DropdownMenu>
                </TableCell>
              </TableRow>
              <TableRow>
                <TableCell className="font-medium">Phenoxyethanol</TableCell>
                <TableCell className="text-right tabular-nums">1.00</TableCell>
                <TableCell>
                  <Badge variant="destructive">At limit</Badge>
                </TableCell>
                <TableCell />
              </TableRow>
            </TableBody>
          </Table>
          <div role="status" aria-label="Loading versions" className="flex flex-col gap-2">
            <Skeleton className="h-4 w-2/3" />
            <Skeleton className="h-4 w-1/2" />
          </div>
        </Section>

        <Section title="Overlays">
          <div className="flex flex-wrap gap-2">
            <Dialog>
              <DialogTrigger render={<Button variant="outline" />}>Open dialog</DialogTrigger>
              <DialogContent>
                <DialogHeader>
                  <DialogTitle>Submit for approval?</DialogTitle>
                  <DialogDescription>The reviewer is notified; you cannot edit until the review ends.</DialogDescription>
                </DialogHeader>
                <DialogFooter>
                  <DialogClose render={<Button variant="outline" />}>Cancel</DialogClose>
                  <DialogClose render={<Button />}>Submit</DialogClose>
                </DialogFooter>
              </DialogContent>
            </Dialog>
            <Button
              variant="outline"
              onClick={() => toast.add({ title: "Formula saved", description: "Version 3 saved as a draft.", type: "success" })}
            >
              Show toast
            </Button>
          </div>
        </Section>
      </CardContent>
    </Card>
  );
}
