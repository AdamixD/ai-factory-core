// Polish texts of the catalogue blocks (ai-factory-core ADR-0036): product UI data, a language
// exception recorded in ADR-0036 and AGENTS.md, like ADR-0023's for source material. Same keys
// as `en.ts` (a unit test compares them).
import type { Messages } from "./en";

const plural = new Intl.PluralRules("pl");
/** "1 wiersz", "2 wiersze", "5 wierszy" (Polish plural categories one, few, many). */
const count = (n: number, one: string, few: string, many: string) => {
  const form = plural.select(n);
  return `${n.toLocaleString("pl")} ${form === "one" ? one : form === "few" ? few : many}`;
};

export const pl = {
  ui: {
    toggleSidebar: "Pokaż lub ukryj panel boczny",
    sidebar: "Nawigacja",
    switchToDark: "Włącz tryb ciemny",
    switchToLight: "Włącz tryb jasny",
    closeToast: "Zamknij powiadomienie",
  },
  shell: {
    breadcrumbs: "Ścieżka nawigacji",
    switchContext: "Zmień obszar roboczy",
    navigation: "Nawigacja",
    skipToContent: "Przejdź do treści",
  },
  states: {
    emptyTitle: "Nic tu jeszcze nie ma",
    noResultsTitle: "Brak wyników",
    noResultsDescription: "Żaden rekord nie pasuje do wyszukiwania ani filtrów.",
    clearFilters: "Wyczyść filtry",
    loading: "Wczytywanie",
    errorTitle: "Coś poszło nie tak",
    errorDescription: "Nie udało się wczytać danych.",
    retry: "Spróbuj ponownie",
    notFoundTitle: "Nie znaleziono strony",
    notFoundDescription: "Adres może zawierać błąd albo strona została przeniesiona.",
    backHome: "Przejdź do strony startowej",
  },
  table: {
    search: "Szukaj",
    reset: "Wyczyść",
    view: "Widok",
    columns: "Kolumny",
    sortAscending: "Sortuj rosnąco",
    sortDescending: "Sortuj malejąco",
    clearSorting: "Wyłącz sortowanie",
    rowsPerPage: "Wierszy na stronie",
    page: (page: number, pages: number) => `Strona ${page} z ${pages}`,
    firstPage: "Pierwsza strona",
    previousPage: "Poprzednia strona",
    nextPage: "Następna strona",
    lastPage: "Ostatnia strona",
    rows: (n: number) => count(n, "wiersz", "wiersze", "wierszy"),
    selected: (n: number) => `Zaznaczono: ${n.toLocaleString("pl")}`,
    selectedOf: (n: number, total: number) => `Zaznaczono ${n.toLocaleString("pl")} z ${count(total, "wiersza", "wierszy", "wierszy")}`,
    selectAll: "Zaznacz wszystkie wiersze na tej stronie",
    selectRow: (label: string) => `Zaznacz: ${label}`,
    selectCount: (min: number, max: number) =>
      min === max ? `Zaznacz ${min.toLocaleString("pl")}` : `Zaznacz od ${min.toLocaleString("pl")} do ${max.toLocaleString("pl")}`,
    selectedOfMax: (n: number, max: number) => `Zaznaczono ${n.toLocaleString("pl")} z ${max.toLocaleString("pl")}`,
    selection: "Zaznaczenie",
    clearSelection: "Wyczyść zaznaczenie",
    bulkActions: "Działania dla zaznaczonych wierszy",
    rowActions: (label: string) => `Działania: ${label}`,
    filterSelected: (n: number) => `Wybrano: ${n.toLocaleString("pl")}`,
    noFilterMatch: "Brak pasujących wartości",
    actions: "Działania",
    bulkFailed: "Nie udało się wykonać działania. Spróbuj ponownie.",
    errorDescription: "Nie udało się wczytać danych. Wyszukiwanie i filtry zostały zachowane.",
  },
  confirm: {
    cancel: "Anuluj",
    failed: "Nie udało się wykonać działania. Spróbuj ponownie lub anuluj.",
  },
  form: {
    errorSummaryTitle: "Wystąpił problem",
    optional: "(opcjonalne)",
    save: "Zapisz",
    saving: "Zapisywanie…",
    cancel: "Anuluj",
    saveChanges: "Zapisz zmiany",
    noChanges: "Brak zmian do zapisania",
    saved: "Zmiany zapisane",
    unsavedTitle: "Wyjść bez zapisywania?",
    unsavedDescription: "Zmiany na tej stronie zostaną utracone, jeśli wyjdziesz teraz.",
    leave: "Wyjdź bez zapisywania",
    stay: "Zostań na stronie",
    submitFailed: "Nie udało się zapisać zmian. Spróbuj ponownie.",
    errorPrefix: "Błąd:",
  },
} satisfies Messages;
