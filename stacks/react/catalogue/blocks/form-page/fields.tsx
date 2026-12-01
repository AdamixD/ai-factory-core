import { type ReactNode, useId } from "react";
import { useController, useFormContext, useWatch } from "react-hook-form";
import { Checkbox } from "@/components/ui/checkbox";
import { Field, FieldContent, FieldDescription, FieldError, FieldLabel, FieldLegend, FieldSet } from "@/components/ui/field";
import { Input } from "@/components/ui/input";
import { RadioGroup, RadioGroupItem } from "@/components/ui/radio-group";
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "@/components/ui/select";
import { Switch } from "@/components/ui/switch";
import { Textarea } from "@/components/ui/textarea";
import { useMessages } from "../i18n";
import { useFieldId } from "./context";

// Form fields of the form page (ai-factory-core ADR-0036, UX standard UX-FORM-*): every field
// has a visible label, optional fields say "(optional)" instead of marking required ones, hint
// text sits under the label, and an error is shown next to the field (prefixed "Error:" for
// screen readers) and linked from the error summary. Values and errors live in the form page.

interface FieldProps {
  /** The field's path in the form values ("title", "address.city"). */
  name: string;
  label: string;
  /** Hint text: what to enter and in which format. */
  description?: ReactNode;
  /** Marks the field "(optional)"; fields are required unless said otherwise (UX-FORM-04). */
  optional?: boolean;
  disabled?: boolean;
}

function useField(name: string) {
  const { control } = useFormContext();
  const { field, fieldState } = useController({ name, control });
  const { ref: inputRef, ...input } = field;
  const id = useFieldId(name);
  const descriptionId = `${id}-description`;
  const errorId = `${id}-error`;
  return { input, inputRef, error: fieldState.error?.message, id, descriptionId, errorId };
}

function Label({ htmlFor, label, optional }: { htmlFor?: string; label: string; optional?: boolean }) {
  const t = useMessages();
  return (
    <FieldLabel htmlFor={htmlFor}>
      {label}
      {optional ? <span className="font-normal text-muted-foreground">{t.form.optional}</span> : null}
    </FieldLabel>
  );
}

function Message({ id, error }: { id: string; error?: string }) {
  const t = useMessages();
  if (!error) return null;
  return (
    <FieldError id={id} role={undefined}>
      <span className="sr-only">{t.form.errorPrefix}</span> {error}
    </FieldError>
  );
}

function describedBy(description: ReactNode, error: string | undefined, descriptionId: string, errorId: string) {
  return [description ? descriptionId : null, error ? errorId : null].filter(Boolean).join(" ") || undefined;
}

/** A text field; `numeric` opens the number keyboard on phones but keeps a text field (UX-FORM-06). */
export function FormInput({
  name,
  label,
  description,
  optional,
  disabled,
  type = "text",
  numeric,
  autoComplete,
  width,
}: FieldProps & {
  type?: "text" | "email" | "tel" | "url" | "password";
  numeric?: boolean;
  autoComplete?: string;
  /** The width shows how long the answer is expected to be (UX-FORM-05). */
  width?: "short" | "medium" | "full";
}) {
  const { input, inputRef, error, id, descriptionId, errorId } = useField(name);
  const widths = { short: "max-w-32", medium: "max-w-sm", full: "" };
  const widthClass = widths[width ?? "full"];
  return (
    <Field data-invalid={error ? true : undefined}>
      <Label htmlFor={id} label={label} optional={optional} />
      {description ? <FieldDescription id={descriptionId}>{description}</FieldDescription> : null}
      <Message id={errorId} error={error} />
      <Input
        id={id}
        type={type}
        inputMode={numeric ? "decimal" : undefined}
        autoComplete={autoComplete}
        disabled={disabled}
        aria-invalid={error ? true : undefined}
        aria-describedby={describedBy(description, error, descriptionId, errorId)}
        className={widthClass}
        name={input.name}
        value={input.value ?? ""}
        onChange={input.onChange}
        onBlur={input.onBlur}
        ref={inputRef}
      />
    </Field>
  );
}

export function FormTextarea({ name, label, description, optional, disabled, rows = 4 }: FieldProps & { rows?: number }) {
  const { input, inputRef, error, id, descriptionId, errorId } = useField(name);
  return (
    <Field data-invalid={error ? true : undefined}>
      <Label htmlFor={id} label={label} optional={optional} />
      {description ? <FieldDescription id={descriptionId}>{description}</FieldDescription> : null}
      <Message id={errorId} error={error} />
      <Textarea
        id={id}
        rows={rows}
        disabled={disabled}
        aria-invalid={error ? true : undefined}
        aria-describedby={describedBy(description, error, descriptionId, errorId)}
        name={input.name}
        value={input.value ?? ""}
        onChange={input.onChange}
        onBlur={input.onBlur}
        ref={inputRef}
      />
    </Field>
  );
}

export interface FormOption {
  value: string;
  label: string;
  description?: string;
}

/** One choice out of many (more than five options); for a few options use FormRadioGroup. */
export function FormSelect({ name, label, description, optional, disabled, options, placeholder }: FieldProps & { options: FormOption[]; placeholder?: string }) {
  const { input, inputRef, error, id, descriptionId, errorId } = useField(name);
  const items = options.map((option) => ({ value: option.value, label: option.label }));
  return (
    <Field data-invalid={error ? true : undefined}>
      <Label htmlFor={id} label={label} optional={optional} />
      {description ? <FieldDescription id={descriptionId}>{description}</FieldDescription> : null}
      <Message id={errorId} error={error} />
      <Select
        items={items}
        value={input.value ?? null}
        onValueChange={(value) => input.onChange(value ?? "")}
        disabled={disabled}
        name={input.name}
        inputRef={inputRef}
      >
        <SelectTrigger
          id={id}
          className="w-full max-w-sm"
          aria-invalid={error ? true : undefined}
          aria-describedby={describedBy(description, error, descriptionId, errorId)}
          onBlur={input.onBlur}
        >
          <SelectValue placeholder={placeholder} />
        </SelectTrigger>
        <SelectContent>
          {options.map((option) => (
            <SelectItem key={option.value} value={option.value}>
              {option.label}
            </SelectItem>
          ))}
        </SelectContent>
      </Select>
    </Field>
  );
}

/** One choice out of a few visible options. */
export function FormRadioGroup({ name, label, description, optional, disabled, options }: FieldProps & { options: FormOption[] }) {
  const { input, inputRef, error, id, descriptionId, errorId } = useField(name);
  const legendId = useId();
  return (
    <FieldSet data-invalid={error ? true : undefined}>
      <FieldLegend id={legendId} variant="label">
        {label}
        {optional ? <OptionalMark /> : null}
      </FieldLegend>
      {description ? <FieldDescription id={descriptionId}>{description}</FieldDescription> : null}
      <Message id={errorId} error={error} />
      <RadioGroup
        id={id}
        aria-labelledby={legendId}
        aria-invalid={error ? true : undefined}
        aria-describedby={describedBy(description, error, descriptionId, errorId)}
        value={input.value ?? ""}
        onValueChange={(value) => input.onChange(value)}
        disabled={disabled}
        inputRef={inputRef}
      >
        {options.map((option) => (
          <Field key={option.value} orientation="horizontal">
            <RadioGroupItem value={option.value} id={`${id}-${option.value}`} />
            <FieldContent>
              <FieldLabel htmlFor={`${id}-${option.value}`} className="font-normal">
                {option.label}
              </FieldLabel>
              {option.description ? <FieldDescription>{option.description}</FieldDescription> : null}
            </FieldContent>
          </Field>
        ))}
      </RadioGroup>
    </FieldSet>
  );
}

function OptionalMark() {
  const t = useMessages();
  return <span className="ml-1 font-normal text-muted-foreground">{t.form.optional}</span>;
}

/** A yes/no answer that is part of the form (agree, include); the form saves it. */
export function FormCheckbox({ name, label, description, disabled }: Omit<FieldProps, "optional">) {
  const { input, inputRef, error, id, descriptionId, errorId } = useField(name);
  return (
    <Field orientation="horizontal" data-invalid={error ? true : undefined}>
      <Checkbox
        id={id}
        checked={Boolean(input.value)}
        onCheckedChange={(checked) => input.onChange(Boolean(checked))}
        onBlur={input.onBlur}
        disabled={disabled}
        inputRef={inputRef}
        aria-invalid={error ? true : undefined}
        aria-describedby={describedBy(description, error, descriptionId, errorId)}
      />
      <FieldContent>
        <FieldLabel htmlFor={id} className="font-normal">
          {label}
        </FieldLabel>
        {description ? <FieldDescription id={descriptionId}>{description}</FieldDescription> : null}
        <Message id={errorId} error={error} />
      </FieldContent>
    </Field>
  );
}

/** An on/off setting (settings page); saved with the page's "Save changes". */
export function FormSwitch({ name, label, description, disabled }: Omit<FieldProps, "optional">) {
  const { input, inputRef, error, id, descriptionId, errorId } = useField(name);
  return (
    <Field orientation="horizontal" data-invalid={error ? true : undefined} className="justify-between">
      <FieldContent>
        <FieldLabel htmlFor={id}>{label}</FieldLabel>
        {description ? <FieldDescription id={descriptionId}>{description}</FieldDescription> : null}
        <Message id={errorId} error={error} />
      </FieldContent>
      <Switch
        id={id}
        checked={Boolean(input.value)}
        onCheckedChange={(checked) => input.onChange(Boolean(checked))}
        disabled={disabled}
        inputRef={inputRef}
        aria-describedby={describedBy(description, error, descriptionId, errorId)}
      />
    </Field>
  );
}

/** The current value of a field, to show or hide other fields (conditional questions). */
export function useFormValue<T = unknown>(name: string): T {
  const { control } = useFormContext();
  return useWatch({ control, name }) as T;
}
