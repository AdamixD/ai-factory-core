import { useEffect, useState } from "react";
import { getSettings, saveSettings } from "@/api/settings";
import { FormInput, FormPageLoading, FormRadioGroup, FormSection, FormSwitch, SettingsPage } from "@/components/blocks/form-page";
import { PageContainer, PageHeader } from "@/components/blocks/page";
import { ErrorState, StateTransition } from "@/components/blocks/states";
import { type Settings, SettingsSchema } from "@/domain/settings";

// Reference application (ai-factory-core ADR-0036): a settings page from the settings block –
// sections, "Save changes" enabled after a change, a toast when saved.

export function WorkspaceSettingsPage() {
  const [settings, setSettings] = useState<Settings>();
  const [failed, setFailed] = useState(false);
  const [attempt, setAttempt] = useState(0);

  useEffect(() => {
    let current = true;
    getSettings().then(
      (value) => current && setSettings(value),
      () => current && setFailed(true),
    );
    return () => {
      current = false;
    };
  }, [attempt]);

  return (
    <PageContainer width="narrow">
      <PageHeader title="Settings" description="How this workspace looks and whom it notifies." />
      <StateTransition state={failed ? "error" : settings ? "content" : "loading"}>
        {failed ? (
          <ErrorState
            onRetry={() => {
              setFailed(false);
              setAttempt((n) => n + 1);
            }}
          />
        ) : !settings ? (
          <FormPageLoading sections={3} />
        ) : (
          <SettingsPage
            schema={SettingsSchema}
            defaultValues={settings}
            onSubmit={async (values) => {
              setSettings(await saveSettings(values));
            }}
          >
            <FormSection id="workspace" title="Workspace" description="The name and contact shown to everyone in the workspace.">
              <FormInput name="workspaceName" label="Workspace name" width="medium" />
              <FormInput name="contactEmail" label="Contact email" type="email" autoComplete="email" width="medium" />
            </FormSection>
            <FormSection id="notifications" title="Notifications" description="Emails the workspace sends.">
              <FormSwitch name="dailyDigest" label="Daily digest" description="A summary of the day's changes every morning." />
              <FormSwitch name="notifyOnAssign" label="Assignment emails" description="An email when a task is assigned to you." />
            </FormSection>
            <FormSection id="display" title="Display" description="How lists are shown.">
              <FormRadioGroup
                name="density"
                label="Row density"
                options={[
                  { value: "comfortable", label: "Comfortable", description: "More space between rows." },
                  { value: "compact", label: "Compact", description: "More rows on the screen." },
                ]}
              />
            </FormSection>
          </SettingsPage>
        )}
      </StateTransition>
    </PageContainer>
  );
}
