import { zodResolver } from "@hookform/resolvers/zod";
import { type ReactNode, useEffect, useId, useRef, useState } from "react";
import { type DefaultValues, type FieldErrors, type FieldValues, FormProvider, type Resolver, useForm } from "react-hook-form";
import type { z } from "zod";
import {
  AlertDialog,
  AlertDialogCancel,
  AlertDialogContent,
  AlertDialogDescription,
  AlertDialogFooter,
  AlertDialogHeader,
  AlertDialogTitle,
} from "@/components/ui/alert-dialog";
import { Button } from "@/components/ui/button";
import { Skeleton } from "@/components/ui/skeleton";
import { Spinner } from "@/components/ui/spinner";
import { toast } from "@/components/ui/toast";
import { useMessages } from "../i18n";
import { ButtonLink, type LinkTo, useLeaveGuard } from "../navigation";
import { PageSection, PageSections } from "../page";
import { FormIdContext, fieldId } from "./context";

// Form page and settings page (ai-factory-core ADR-0036, UX standard UX-FORM-*, GOV.UK
// "Validation" and "Error summary" patterns, OGL v3): validation runs on submit; on errors an
// error summary titled "There is a problem" lists them as links to the fields and takes the
// focus, and each field shows its message; the browser's own validation bubbles are off. The
// submit shows that it is pending and cannot run twice; errors returned by the API are shown
// on their fields with the values kept; leaving with unsaved changes asks first.

/** What `onSubmit` may return: errors from the API, per field path or for the whole form. */
export interface SubmitResult {
  fieldErrors?: Record<string, string>;
  formError?: string;
}

interface SummaryItem {
  name: string;
  message: string;
}

function flatten(errors: FieldErrors, prefix = ""): SummaryItem[] {
  return Object.entries(errors).flatMap(([key, value]) => {
    if (!value || key === "root") return [];
    const name = prefix ? `${prefix}.${key}` : key;
    if (typeof value.message === "string") return [{ name, message: value.message }];
    return flatten(value as FieldErrors, name);
  });
}

/** GOV.UK error summary: a list of the problems, each a link that moves the focus to its field. */
function ErrorSummary({ items, formError, prefix, focusKey }: { items: SummaryItem[]; formError?: string; prefix: string; focusKey: number }) {
  const t = useMessages();
  const ref = useRef<HTMLDivElement>(null);
  const focused = useRef(0);
  const titleId = useId();
  // Each failed submit moves the focus to the summary once, as soon as it is on the screen.
  useEffect(() => {
    if (focusKey && focusKey !== focused.current && ref.current) {
      focused.current = focusKey;
      ref.current.focus();
    }
  });
  if (!items.length && !formError) return null;
  return (
    <div
      ref={ref}
      tabIndex={-1}
      aria-labelledby={titleId}
      className="flex flex-col gap-2 rounded-lg border border-destructive p-4 outline-none focus-visible:ring-3 focus-visible:ring-ring/30"
    >
      <h2 id={titleId} className="font-semibold text-destructive">
        {t.form.errorSummaryTitle}
      </h2>
      {formError ? <p>{formError}</p> : null}
      {items.length ? (
        <ul className="flex flex-col gap-1">
          {items.map((item) => (
            <li key={item.name}>
              <a
                href={`#${fieldId(prefix, item.name)}`}
                className="font-medium text-destructive underline underline-offset-4"
                onClick={(event) => {
                  event.preventDefault();
                  document.getElementById(fieldId(prefix, item.name))?.focus();
                }}
              >
                {item.message}
              </a>
            </li>
          ))}
        </ul>
      ) : null}
    </div>
  );
}

function LeaveDialog({ open, onLeave, onStay }: { open: boolean; onLeave: () => void; onStay: () => void }) {
  const t = useMessages();
  return (
    <AlertDialog open={open} onOpenChange={(next) => (next ? undefined : onStay())}>
      <AlertDialogContent>
        <AlertDialogHeader>
          <AlertDialogTitle>{t.form.unsavedTitle}</AlertDialogTitle>
          <AlertDialogDescription>{t.form.unsavedDescription}</AlertDialogDescription>
        </AlertDialogHeader>
        <AlertDialogFooter>
          <AlertDialogCancel>{t.form.stay}</AlertDialogCancel>
          <Button variant="destructive" onClick={onLeave}>
            {t.form.leave}
          </Button>
        </AlertDialogFooter>
      </AlertDialogContent>
    </AlertDialog>
  );
}

interface FormBaseProps<TSchema extends z.ZodType<FieldValues, FieldValues>> {
  schema: TSchema;
  defaultValues: DefaultValues<z.input<TSchema>>;
  /**
   * Saves the values; may return errors from the API to show on the fields or for the form.
   * If it throws, the summary says the changes could not be saved and the values stay.
   */
  onSubmit: (values: z.output<TSchema>) => Promise<SubmitResult | void> | SubmitResult | void;
  /** The sections (FormSection) with the fields. */
  children: ReactNode;
}

function useFormPage<TSchema extends z.ZodType<FieldValues, FieldValues>>({ schema, defaultValues, onSubmit }: Omit<FormBaseProps<TSchema>, "children">) {
  const t = useMessages();
  const form = useForm<z.input<TSchema>, unknown, z.output<TSchema>>({
    resolver: zodResolver(schema as never) as unknown as Resolver<z.input<TSchema>, unknown, z.output<TSchema>>,
    defaultValues,
    mode: "onSubmit",
    reValidateMode: "onChange",
    shouldFocusError: false,
  });
  const [formError, setFormError] = useState<string>();
  const [focusKey, setFocusKey] = useState(0);
  const guard = useLeaveGuard(form.formState.isDirty && !form.formState.isSubmitting);

  const submit = (onSaved: (values: z.output<TSchema>) => void) =>
    form.handleSubmit(
      async (values) => {
        setFormError(undefined);
        let result: SubmitResult | void;
        try {
          result = await onSubmit(values);
        } catch {
          // an error the product did not map to fields: say so in the summary, keep the values
          result = { formError: t.form.submitFailed };
        }
        if (result && (result.formError || (result.fieldErrors && Object.keys(result.fieldErrors).length))) {
          for (const [name, message] of Object.entries(result.fieldErrors ?? {})) {
            form.setError(name as never, { type: "server", message });
          }
          setFormError(result.formError);
          setFocusKey((n) => n + 1);
          return;
        }
        onSaved(values);
      },
      () => {
        setFormError(undefined);
        setFocusKey((n) => n + 1);
      },
    );
  return { form, formError, focusKey, guard, submit };
}

// The sticky footer with the page's actions; the loading state keeps the same footer.
const footerClass =
  "sticky bottom-0 z-10 -mx-6 flex items-center justify-end gap-2 border-t bg-background/95 px-6 py-3 supports-backdrop-filter:backdrop-blur-sm";

function FormShell({
  form,
  formError,
  focusKey,
  guard,
  onSubmit,
  children,
  footer,
  label,
}: {
  form: ReturnType<typeof useForm<FieldValues>>;
  formError?: string;
  focusKey: number;
  guard: ReturnType<typeof useLeaveGuard>;
  onSubmit: () => void;
  children: ReactNode;
  footer: ReactNode;
  label?: string;
}) {
  const prefix = useId().replace(/:/g, "");
  const items = flatten(form.formState.errors);
  return (
    <FormIdContext.Provider value={prefix}>
      <FormProvider {...form}>
        <form noValidate aria-label={label} onSubmit={onSubmit} className="flex flex-col">
          <ErrorSummary items={items} formError={formError} prefix={prefix} focusKey={focusKey} />
          <PageSections>{children}</PageSections>
          <div className={footerClass}>{footer}</div>
        </form>
      </FormProvider>
      <LeaveDialog open={guard.blocked} onLeave={guard.leave} onStay={guard.stay} />
    </FormIdContext.Provider>
  );
}

function SubmitButton({
  pending,
  disabled,
  describedBy,
  children,
}: {
  pending: boolean;
  disabled?: boolean;
  describedBy?: string;
  children: ReactNode;
}) {
  const t = useMessages();
  return (
    <Button type="submit" disabled={pending || disabled} aria-busy={pending || undefined} aria-describedby={describedBy}>
      {pending ? <Spinner data-icon="inline-start" aria-hidden /> : null}
      {pending ? t.form.saving : children}
    </Button>
  );
}

export interface FormPageProps<TSchema extends z.ZodType<FieldValues, FieldValues>> extends FormBaseProps<TSchema> {
  /** The verb of the submit button: "Create task", "Send for approval". */
  submitLabel: string;
  /** Where "Cancel" leads (the list the form was opened from). */
  cancelTo?: LinkTo;
  /** After a successful save (navigate to the new record, show a toast). */
  onSuccess?: (values: z.output<TSchema>) => void;
  /** Accessible name of the form, when the page has more than one. */
  label?: string;
}

/** A create or edit form: sections, the error summary and a sticky footer with the actions. */
export function FormPage<TSchema extends z.ZodType<FieldValues, FieldValues>>({
  submitLabel,
  cancelTo,
  onSuccess,
  label,
  children,
  ...options
}: FormPageProps<TSchema>) {
  const t = useMessages();
  const { form, formError, focusKey, guard, submit } = useFormPage(options);
  const onSubmit = submit((values) => {
    guard.release();
    form.reset(values as never);
    onSuccess?.(values);
  });
  return (
    <FormShell
      form={form as never}
      formError={formError}
      focusKey={focusKey}
      guard={guard}
      onSubmit={onSubmit}
      label={label}
      footer={
        <>
          {cancelTo ? (
            <ButtonLink variant="outline" to={cancelTo}>
              {t.form.cancel}
            </ButtonLink>
          ) : null}
          <SubmitButton pending={form.formState.isSubmitting}>{submitLabel}</SubmitButton>
        </>
      }
    >
      {children}
    </FormShell>
  );
}

export interface SettingsPageProps<TSchema extends z.ZodType<FieldValues, FieldValues>> extends FormBaseProps<TSchema> {
  /** Text of the toast after a successful save (default "Changes saved"). */
  savedMessage?: string;
  label?: string;
}

/** Settings: the same sections and validation; "Save changes" is enabled only after a change. */
export function SettingsPage<TSchema extends z.ZodType<FieldValues, FieldValues>>({ savedMessage, label, children, ...options }: SettingsPageProps<TSchema>) {
  const t = useMessages();
  const noChangesId = useId();
  const { form, formError, focusKey, guard, submit } = useFormPage(options);
  const onSubmit = submit((values) => {
    form.reset(values as never);
    toast.add({ title: savedMessage ?? t.form.saved, type: "success" });
  });
  return (
    <FormShell
      form={form as never}
      formError={formError}
      focusKey={focusKey}
      guard={guard}
      onSubmit={onSubmit}
      label={label}
      footer={
        <>
          {form.formState.isDirty ? (
            <Button variant="ghost" onClick={() => form.reset()}>
              {t.form.cancel}
            </Button>
          ) : (
            // why "Save changes" is disabled (UX-ACT-05)
            <span id={noChangesId} className="text-muted-foreground">
              {t.form.noChanges}
            </span>
          )}
          <SubmitButton
            pending={form.formState.isSubmitting}
            disabled={!form.formState.isDirty}
            describedBy={form.formState.isDirty ? undefined : noChangesId}
          >
            {t.form.saveChanges}
          </SubmitButton>
        </>
      }
    >
      {children}
    </FormShell>
  );
}

/** A section of a form or settings page: its title and description left, its fields right. */
export const FormSection = PageSection;

/**
 * A form or settings page while its data loads (UX-STATE-03): skeleton sections in the section
 * layout (title and description on the left, fields on the right) and the footer with the
 * action, so the page keeps its layout when the form arrives (each section shows two fields,
 * so its height is close to, not exactly, the loaded one); announced once to screen readers.
 */
export function FormPageLoading({ sections = 3, label }: { sections?: number; label?: string }) {
  const t = useMessages();
  return (
    <div role="status" aria-label={label ?? t.states.loading} className="flex flex-col">
      <PageSections>
        {Array.from({ length: sections }, (_, index) => (
          <div key={index} data-slot="form-page-loading-section" className="grid gap-x-10 gap-y-4 py-6 md:grid-cols-3">
            <div className="flex flex-col gap-2">
              <Skeleton className="h-4 w-28" />
              <Skeleton className="h-3 w-full max-w-52" />
              <Skeleton className="h-3 w-2/3 max-w-36" />
            </div>
            <div className="flex min-w-0 flex-col gap-6 md:col-span-2">
              {[0, 1].map((field) => (
                <div key={field} className="flex flex-col gap-2">
                  <Skeleton className="h-3.5 w-24" />
                  <Skeleton className="h-8 w-full max-w-sm" />
                </div>
              ))}
            </div>
          </div>
        ))}
      </PageSections>
      <div data-slot="form-page-loading-footer" className={footerClass}>
        <Skeleton className="h-8 w-28" />
      </div>
    </div>
  );
}
