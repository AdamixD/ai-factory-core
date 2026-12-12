import {
  BoldIcon,
  ChevronsUpDownIcon,
  GitCompareIcon,
  InfoIcon,
  ItalicIcon,
  ListIcon,
  MoreHorizontalIcon,
  PlusIcon,
  SearchIcon,
  TableIcon,
  TriangleAlertIcon,
  UnderlineIcon,
} from "lucide-react";
import { type ReactNode, useId, useState } from "react";
import { z } from "zod";
import { ConfirmDialog } from "@/components/blocks/confirm-dialog";
import {
  DataTable,
  numberColumn,
  PriorityBadge,
  type ShortSelection,
  type StatusOptions,
  StatusBadge,
  statusColumn,
  tableSearch,
  textColumn,
  TypeIcon,
} from "@/components/blocks/data-table";
import { FormInput, FormPage, FormPageLoading, FormSection, FormSwitch } from "@/components/blocks/form-page";
import { PageContainer, PageHeader, PageSection } from "@/components/blocks/page";
import { Sparkline } from "@/components/blocks/sparkline";
import { EmptyState, ErrorState, LoadingState, NoResults, NotFound, RouteError, RoutePending } from "@/components/blocks/states";
import { Alert, AlertDescription, AlertTitle } from "@/components/ui/alert";
import {
  AlertDialog,
  AlertDialogCancel,
  AlertDialogContent,
  AlertDialogDescription,
  AlertDialogFooter,
  AlertDialogHeader,
  AlertDialogTitle,
  AlertDialogTrigger,
} from "@/components/ui/alert-dialog";
import { Avatar, AvatarFallback, AvatarGroup } from "@/components/ui/avatar";
import { Badge } from "@/components/ui/badge";
import { Breadcrumb, BreadcrumbItem, BreadcrumbLink, BreadcrumbList, BreadcrumbPage, BreadcrumbSeparator } from "@/components/ui/breadcrumb";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Checkbox } from "@/components/ui/checkbox";
import { Collapsible, CollapsibleContent, CollapsibleTrigger } from "@/components/ui/collapsible";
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
  DropdownMenuGroup,
  DropdownMenuItem,
  DropdownMenuSeparator,
  DropdownMenuTrigger,
} from "@/components/ui/dropdown-menu";
import { Field, FieldDescription, FieldError, FieldGroup, FieldLabel } from "@/components/ui/field";
import { Input } from "@/components/ui/input";
import { InputGroup, InputGroupAddon, InputGroupInput } from "@/components/ui/input-group";
import { Kbd } from "@/components/ui/kbd";
import { Label } from "@/components/ui/label";
import {
  Pagination,
  PaginationContent,
  PaginationItem,
  PaginationLink,
  PaginationNext,
  PaginationPrevious,
} from "@/components/ui/pagination";
import { Popover, PopoverContent, PopoverDescription, PopoverHeader, PopoverTitle, PopoverTrigger } from "@/components/ui/popover";
import { Progress, ProgressLabel, ProgressValue } from "@/components/ui/progress";
import { RadioGroup, RadioGroupItem } from "@/components/ui/radio-group";
import { ScrollArea } from "@/components/ui/scroll-area";
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "@/components/ui/select";
import { Separator } from "@/components/ui/separator";
import { Sheet, SheetContent, SheetDescription, SheetHeader, SheetTitle, SheetTrigger } from "@/components/ui/sheet";
import { Skeleton } from "@/components/ui/skeleton";
import { Spinner } from "@/components/ui/spinner";
import { Switch } from "@/components/ui/switch";
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from "@/components/ui/table";
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs";
import { Textarea } from "@/components/ui/textarea";
import { toast } from "@/components/ui/toast";
import { Toggle } from "@/components/ui/toggle";
import { ToggleGroup, ToggleGroupItem } from "@/components/ui/toggle-group";
import { Tooltip, TooltipContent, TooltipTrigger } from "@/components/ui/tooltip";

// Every component and block of the UI catalogue in its main states, at /catalogue. It is the page
// the end-to-end test scans in light and dark mode (ai-factory-core ADR-0032, ADR-0036), and a
// quick visual reference while building screens. It composes the catalogue like any feature.

const phases = [
  { label: "A – Water phase", value: "A" },
  { label: "B – Oil phase", value: "B" },
  { label: "C – Cool-down", value: "C" },
];

function Section({ title, description, children }: { title: string; description?: string; children: ReactNode }) {
  const id = useId();
  return (
    <Card>
      <CardHeader>
        <CardTitle>
          <h2 id={id}>{title}</h2>
        </CardTitle>
        {description ? <CardDescription>{description}</CardDescription> : null}
      </CardHeader>
      <CardContent className="flex flex-col gap-4">{children}</CardContent>
    </Card>
  );
}

type Phase = "within" | "at" | "over";
interface Ingredient {
  id: string;
  inci: string;
  phase: Phase;
  share: number;
}
const LIMITS: StatusOptions<Phase> = {
  within: { label: "Within limit", tone: "success" },
  at: { label: "At limit", tone: "warning" },
  over: { label: "Over limit", tone: "destructive" },
};
const ingredients: Ingredient[] = [
  { id: "1", inci: "Aqua", phase: "within", share: 71.4 },
  { id: "2", inci: "Glycerin", phase: "within", share: 5 },
  { id: "3", inci: "Niacinamide", phase: "over", share: 7 },
  { id: "4", inci: "Phenoxyethanol", phase: "at", share: 1 },
  { id: "5", inci: "Tocopherol", phase: "within", share: 0.5 },
];
const ingredientSearch = tableSearch({ filters: ["phase"] });
const ingredientColumns = [
  textColumn<Ingredient>("inci", "INCI name", { variant: "strong" }),
  statusColumn<Ingredient, Phase>("phase", "Limit", { options: LIMITS }),
  numberColumn<Ingredient>("share", "% w/w"),
];
type VersionStatus = "draft" | "review" | "approved";
interface FormulaVersion {
  id: string;
  version: string;
  status: VersionStatus;
  author: string;
}
const VERSION_STATUSES: StatusOptions<VersionStatus> = {
  draft: { label: "Draft", tone: "neutral" },
  review: { label: "In review", tone: "info" },
  approved: { label: "Approved", tone: "success" },
};
const formulaVersions: FormulaVersion[] = [
  { id: "4", version: "Version 4", status: "draft", author: "Adam Nowak" },
  { id: "3", version: "Version 3", status: "review", author: "Ewa Wiśniewska" },
  { id: "2", version: "Version 2", status: "approved", author: "Ewa Wiśniewska" },
  { id: "1", version: "Version 1", status: "approved", author: "Jan Kowalski" },
];
const versionColumns = [
  textColumn<FormulaVersion>("version", "Version", { variant: "strong" }),
  statusColumn<FormulaVersion, VersionStatus>("status", "Status", { options: VERSION_STATUSES }),
  textColumn<FormulaVersion>("author", "Changed by"),
];
const compareVersions: ShortSelection<FormulaVersion> = {
  max: 2,
  action: { label: "Compare", icon: GitCompareIcon, min: 2, href: (rows) => `/catalogue?compare=${rows.map((row) => row.id).join(",")}` },
};
const sampleForm = z.object({ name: z.string().trim().min(1, "Enter the formula name"), draft: z.boolean() });

function ConfirmExample() {
  const [open, setOpen] = useState(false);
  return (
    <>
      <Button variant="destructive" onClick={() => setOpen(true)}>
        Delete 3 formulas
      </Button>
      <ConfirmDialog
        open={open}
        onOpenChange={setOpen}
        title="Delete 3 formulas?"
        description="The formulas and their versions are removed for everyone. This cannot be undone."
        confirmLabel="Delete 3 formulas"
        destructive
        onConfirm={() => {
          toast.add({ title: "3 formulas deleted", type: "success" });
        }}
      />
    </>
  );
}

export function CatalogueShowcase() {
  return (
    <PageContainer>
      <PageHeader title="UI catalogue" description="Every catalogue component and block in its main states." />
      <div className="grid gap-6 xl:grid-cols-2">
        <Section title="Actions" description="Buttons, toggles and keyboard hints.">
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
          <div className="flex flex-wrap items-center gap-4">
            <Toggle aria-label="Bold" variant="outline" defaultPressed>
              <BoldIcon />
            </Toggle>
            <ToggleGroup variant="outline" defaultValue={["table"]} aria-label="View">
              <ToggleGroupItem value="table" aria-label="Table view">
                <TableIcon />
              </ToggleGroupItem>
              <ToggleGroupItem value="list" aria-label="List view">
                <ListIcon />
              </ToggleGroupItem>
            </ToggleGroup>
            <ToggleGroup multiple defaultValue={["italic"]} aria-label="Text style">
              <ToggleGroupItem value="italic" aria-label="Italic">
                <ItalicIcon />
              </ToggleGroupItem>
              <ToggleGroupItem value="underline" aria-label="Underline">
                <UnderlineIcon />
              </ToggleGroupItem>
            </ToggleGroup>
            <span className="text-muted-foreground">
              Search <Kbd>⌘</Kbd> <Kbd>K</Kbd>
            </span>
          </div>
        </Section>

        <Section title="Status and feedback" description="A status always shows its label next to its colour; only an exception is tinted.">
          <div className="flex flex-wrap gap-2">
            <Badge>Approved</Badge>
            <Badge variant="secondary">Within limit</Badge>
            <Badge variant="outline">Draft</Badge>
            <Badge variant="destructive">Over limit</Badge>
          </div>
          <div className="flex flex-wrap gap-2">
            <StatusBadge label="To do" tone="neutral" />
            <StatusBadge label="In progress" tone="info" />
            <StatusBadge label="Done" tone="success" />
            <StatusBadge label="Awaits decision" tone="warning" />
            <StatusBadge label="Blocked" tone="destructive" />
          </div>
          <div className="flex flex-wrap items-center gap-2">
            <PriorityBadge priority="P0" />
            <PriorityBadge priority="P1" />
            <PriorityBadge priority="P2" />
            <PriorityBadge priority="P3" />
            <span className="inline-flex items-center gap-1.5 font-mono text-muted-foreground">
              <TypeIcon type="epic" label="Epic" />
              E3
            </span>
            <span className="inline-flex items-center gap-1.5 font-mono text-muted-foreground">
              <TypeIcon type="story" label="User Story" />
              US-04
            </span>
            <span className="inline-flex items-center gap-1.5 font-mono text-muted-foreground">
              <TypeIcon type="task" label="Task" />
              T-05
            </span>
            <span className="inline-flex items-center gap-1.5 font-mono text-muted-foreground">
              <TypeIcon type="bug" label="Bug" />
              #619
            </span>
          </div>
          <Alert>
            <InfoIcon />
            <AlertTitle>Review requested</AlertTitle>
            <AlertDescription>The reviewer is notified and the formula is locked until the review ends.</AlertDescription>
          </Alert>
          <Alert variant="destructive">
            <TriangleAlertIcon />
            <AlertTitle>Limit exceeded</AlertTitle>
            <AlertDescription>Niacinamide is limited to 5.00 % in leave-on products.</AlertDescription>
          </Alert>
          <div className="flex items-center gap-2 text-muted-foreground">
            <Spinner aria-label="Saving" />
            Saving…
          </div>
        </Section>

        <Section title="Progress and trends" description="A share of a known whole, and a trend that always has its value in words beside it.">
          <Progress value={60}>
            <ProgressLabel>Formulas reviewed</ProgressLabel>
            <ProgressValue />
          </Progress>
          <div className="grid max-w-xs gap-1">
            <span className="text-sm text-muted-foreground">Batches per day, last 7 days</span>
            <span className="text-2xl font-semibold tabular-nums">12 today</span>
            <Sparkline data={[4, 6, null, 5, 9, 8, 12]} />
          </div>
        </Section>

        <Section title="Form" description="Fields, choices and settings.">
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
            <Field>
              <FieldLabel htmlFor="showcase-search">Search formulas</FieldLabel>
              <InputGroup>
                <InputGroupAddon>
                  <SearchIcon />
                </InputGroupAddon>
                <InputGroupInput id="showcase-search" placeholder="Code or name" />
              </InputGroup>
            </Field>
            <Field orientation="horizontal">
              <Checkbox id="showcase-allergen" defaultChecked />
              <Label htmlFor="showcase-allergen">Declare on the allergen list</Label>
            </Field>
            <Field orientation="horizontal">
              <Switch id="showcase-digest" defaultChecked />
              <Label htmlFor="showcase-digest">Daily digest</Label>
            </Field>
            <Field>
              <Label id="showcase-batch">Batch size</Label>
              <RadioGroup defaultValue="pilot" aria-labelledby="showcase-batch">
                {[
                  ["lab", "Laboratory (1 kg)"],
                  ["pilot", "Pilot (50 kg)"],
                  ["production", "Production (1,000 kg)"],
                ].map(([value, label]) => (
                  <Field key={value} orientation="horizontal">
                    <RadioGroupItem value={value} id={`showcase-batch-${value}`} />
                    <Label htmlFor={`showcase-batch-${value}`} className="font-normal">
                      {label}
                    </Label>
                  </Field>
                ))}
              </RadioGroup>
            </Field>
            <Field>
              <FieldLabel htmlFor="showcase-notes">Notes</FieldLabel>
              <Textarea id="showcase-notes" placeholder="Visible to reviewers" />
            </Field>
          </FieldGroup>
        </Section>

        <Section title="Data" description="Tables, pagination, people and long lists.">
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
                  <StatusBadge label="Within limit" tone="success" />
                </TableCell>
                <TableCell>
                  <DropdownMenu>
                    <DropdownMenuTrigger render={<Button variant="ghost" size="icon-sm" aria-label="Actions for Glycerin" />}>
                      <MoreHorizontalIcon />
                    </DropdownMenuTrigger>
                    <DropdownMenuContent align="end">
                      <DropdownMenuGroup>
                        <DropdownMenuItem>Edit</DropdownMenuItem>
                        <DropdownMenuItem>Move to phase…</DropdownMenuItem>
                      </DropdownMenuGroup>
                      <DropdownMenuSeparator />
                      <DropdownMenuGroup>
                        <DropdownMenuItem variant="destructive">Remove</DropdownMenuItem>
                      </DropdownMenuGroup>
                    </DropdownMenuContent>
                  </DropdownMenu>
                </TableCell>
              </TableRow>
              <TableRow>
                <TableCell className="font-medium">Phenoxyethanol</TableCell>
                <TableCell className="text-right tabular-nums">1.00</TableCell>
                <TableCell>
                  <StatusBadge label="At limit" tone="warning" />
                </TableCell>
                <TableCell />
              </TableRow>
            </TableBody>
          </Table>
          <Pagination aria-label="Ingredient pages">
            <PaginationContent>
              <PaginationItem>
                <PaginationPrevious href="#" />
              </PaginationItem>
              <PaginationItem>
                <PaginationLink href="#" isActive>
                  1
                </PaginationLink>
              </PaginationItem>
              <PaginationItem>
                <PaginationLink href="#">2</PaginationLink>
              </PaginationItem>
              <PaginationItem>
                <PaginationNext href="#" />
              </PaginationItem>
            </PaginationContent>
          </Pagination>
          <div className="flex items-center gap-4">
            <AvatarGroup>
              {["AN", "PZ", "EW"].map((initials) => (
                <Avatar key={initials}>
                  <AvatarFallback>{initials}</AvatarFallback>
                </Avatar>
              ))}
            </AvatarGroup>
            <span className="text-muted-foreground">3 reviewers</span>
          </div>
          <ScrollArea className="h-32 rounded-lg border">
            <ul className="flex flex-col gap-2 p-3" aria-label="Versions">
              {Array.from({ length: 12 }, (_, i) => (
                <li key={i} className="flex justify-between gap-4">
                  <span>Version {12 - i}</span>
                  <span className="text-muted-foreground tabular-nums">2026-11-{String(30 - i).padStart(2, "0")}</span>
                </li>
              ))}
            </ul>
          </ScrollArea>
          <div role="status" aria-label="Loading versions" className="flex flex-col gap-2">
            <Skeleton className="h-4 w-2/3" />
            <Skeleton className="h-4 w-1/2" />
          </div>
        </Section>

        <Section title="Navigation" description="Breadcrumbs, tabs and sections that open.">
          <Breadcrumb>
            <BreadcrumbList>
              <BreadcrumbItem>
                <BreadcrumbLink href="#">Formulas</BreadcrumbLink>
              </BreadcrumbItem>
              <BreadcrumbSeparator />
              <BreadcrumbItem>
                <BreadcrumbPage>FM-1042</BreadcrumbPage>
              </BreadcrumbItem>
            </BreadcrumbList>
          </Breadcrumb>
          <Tabs defaultValue="composition">
            <TabsList>
              <TabsTrigger value="composition">Composition</TabsTrigger>
              <TabsTrigger value="stability">Stability</TabsTrigger>
              <TabsTrigger value="history">History</TabsTrigger>
            </TabsList>
            <TabsContent value="composition" className="text-muted-foreground">
              24 ingredients in 3 phases.
            </TabsContent>
            <TabsContent value="stability" className="text-muted-foreground">
              Stable for 12 weeks at 40 °C.
            </TabsContent>
            <TabsContent value="history" className="text-muted-foreground">
              4 versions.
            </TabsContent>
          </Tabs>
          <Collapsible className="flex flex-col gap-2">
            <CollapsibleTrigger render={<Button variant="ghost" size="sm" className="self-start" />}>
              <ChevronsUpDownIcon data-icon="inline-start" />
              Show the 2 earlier reviews
            </CollapsibleTrigger>
            <CollapsibleContent className="flex flex-col gap-1 text-muted-foreground">
              <p>Approved by Ewa Wiśniewska on 2026-11-12.</p>
              <p>Returned by Marek Kowalski on 2026-11-08.</p>
            </CollapsibleContent>
          </Collapsible>
        </Section>

        <Section title="Overlays" description="Dialogs, sheets, popovers and notifications.">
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
            <AlertDialog>
              <AlertDialogTrigger render={<Button variant="outline" />}>Open alert dialog</AlertDialogTrigger>
              <AlertDialogContent>
                <AlertDialogHeader>
                  <AlertDialogTitle>Discard the draft?</AlertDialogTitle>
                  <AlertDialogDescription>The changes since the last save are lost.</AlertDialogDescription>
                </AlertDialogHeader>
                <AlertDialogFooter>
                  <AlertDialogCancel>Keep editing</AlertDialogCancel>
                  <AlertDialogCancel render={<Button variant="destructive" />}>Discard the draft</AlertDialogCancel>
                </AlertDialogFooter>
              </AlertDialogContent>
            </AlertDialog>
            <Sheet>
              <SheetTrigger render={<Button variant="outline" />}>Open sheet</SheetTrigger>
              <SheetContent>
                <SheetHeader>
                  <SheetTitle>FM-1042 Hydrating day cream</SheetTitle>
                  <SheetDescription>Version 4 · approved on 2026-11-28</SheetDescription>
                </SheetHeader>
              </SheetContent>
            </Sheet>
            <Popover>
              <PopoverTrigger render={<Button variant="outline" />}>Open popover</PopoverTrigger>
              <PopoverContent>
                <PopoverHeader>
                  <PopoverTitle>Draft</PopoverTitle>
                  <PopoverDescription>A version you can still change. It goes for approval only when you submit it.</PopoverDescription>
                </PopoverHeader>
              </PopoverContent>
            </Popover>
            <Button
              variant="outline"
              onClick={() => toast.add({ title: "Formula saved", description: "Version 3 saved as a draft.", type: "success" })}
            >
              Show toast
            </Button>
            <ConfirmExample />
          </div>
        </Section>
      </div>

      <Section title="Page states" description="Blocks for empty data, no results, loading and errors.">
        <div className="grid gap-4 lg:grid-cols-2">
          <div className="rounded-lg border">
            <EmptyState title="No formulas yet" description="Formulas you create appear here." action={<Button>New formula</Button>} />
          </div>
          <div className="rounded-lg border">
            <NoResults onClear={() => undefined} />
          </div>
          <div className="rounded-lg border">
            <LoadingState rows={4} label="Loading formulas" />
          </div>
          <div className="rounded-lg border">
            <ErrorState onRetry={() => undefined} />
          </div>
          <div className="overflow-hidden rounded-lg border px-6 lg:col-span-2">
            <FormPageLoading sections={1} label="Loading settings" />
          </div>
        </div>
      </Section>

      <Section title="Data table" description="The data-table block in client mode: search, a faceted filter, sorting, selection with bulk actions.">
        <DataTable
          mode="client"
          label="Ingredients of FM-1042"
          data={ingredients}
          columns={ingredientColumns}
          search={ingredientSearch}
          searchPlaceholder="Search ingredients"
          getRowId={(row) => row.id}
          rowLabel={(row) => row.inci}
          filters={{ phase: { title: "Limit", options: Object.entries(LIMITS).map(([value, { label }]) => ({ value, label })) } }}
          selection={{ actions: [{ label: "Export", run: (rows) => `${rows.length} ingredients exported` }] }}
          empty={<EmptyState title="No ingredients yet" />}
        />
      </Section>

      <Section title="Short table" description="The data-table block in short mode: every row, local sorting, at most two ticked versions for one action.">
        <DataTable
          mode="short"
          label="Versions of FM-1042"
          data={formulaVersions}
          columns={versionColumns}
          getRowId={(row) => row.id}
          rowLabel={(row) => row.version}
          selection={compareVersions}
          empty={<EmptyState title="No versions yet" />}
        />
      </Section>

      <Section title="Short table states" description="The short mode without a selection, and while it loads, when loading fails and without any rows.">
        <div className="grid gap-4 lg:grid-cols-2">
          <DataTable
            mode="short"
            label="Versions of FM-1041"
            data={formulaVersions}
            columns={versionColumns}
            getRowId={(row) => row.id}
            rowLabel={(row) => row.version}
            empty={<EmptyState title="No versions yet" />}
          />
          <DataTable
            mode="short"
            label="Versions of FM-1043"
            data={undefined}
            columns={versionColumns}
            getRowId={(row) => row.id}
            rowLabel={(row) => row.version}
            empty={<EmptyState title="No versions yet" />}
          />
          <DataTable
            mode="short"
            label="Versions of FM-1044"
            data={undefined}
            error
            onRetry={() => undefined}
            columns={versionColumns}
            getRowId={(row) => row.id}
            rowLabel={(row) => row.version}
            empty={<EmptyState title="No versions yet" />}
          />
          <DataTable
            mode="short"
            label="Versions of FM-1045"
            data={[]}
            columns={versionColumns}
            getRowId={(row) => row.id}
            rowLabel={(row) => row.version}
            empty={<EmptyState title="No versions of FM-1045 yet" description="Versions appear here once the formula is saved." />}
          />
        </div>
      </Section>

      <Section title="Form page" description="The form-page block: sections, the error summary on submit, a sticky footer.">
        <FormPage
          schema={sampleForm}
          defaultValues={{ name: "", draft: true }}
          onSubmit={() => undefined}
          submitLabel="Save formula"
          label="Sample formula"
        >
          <FormSection title="Formula" description="The name shown in every list.">
            <FormInput name="name" label="Formula name" width="medium" />
            <FormSwitch name="draft" label="Keep as a draft" description="Drafts are not sent for approval." />
          </FormSection>
        </FormPage>
      </Section>

      <Section title="Route views" description="What the router shows for an unknown address, while a page loads and when it fails.">
        <div className="grid gap-4 lg:grid-cols-3">
          <div className="rounded-lg border">
            <NotFound />
          </div>
          <div className="rounded-lg border">
            <RoutePending />
          </div>
          <div className="rounded-lg border">
            <RouteError error={new Error("example")} reset={() => undefined} />
          </div>
        </div>
      </Section>

      <Section title="Page sections" description="The two-column layout of forms and settings.">
        <PageSection title="Composition" description="Ingredients in the order of the phases.">
          <Field>
            <FieldLabel htmlFor="showcase-section-name">Formula name</FieldLabel>
            <Input id="showcase-section-name" defaultValue="Hydrating day cream" />
          </Field>
        </PageSection>
        <Separator />
        <PageSection title="Review" description="Who approves the formula.">
          <p className="text-muted-foreground">Ewa Wiśniewska</p>
        </PageSection>
      </Section>
    </PageContainer>
  );
}
