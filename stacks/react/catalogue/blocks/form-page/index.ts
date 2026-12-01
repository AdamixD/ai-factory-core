// Form page block (ai-factory-core ADR-0036): import everything a form or settings page needs from here.
export {
  FormCheckbox,
  FormInput,
  type FormOption,
  FormRadioGroup,
  FormSelect,
  FormSwitch,
  FormTextarea,
  useFormValue,
} from "./fields";
export { FormPage, FormPageLoading, type FormPageProps, FormSection, SettingsPage, type SettingsPageProps, type SubmitResult } from "./form-page";
