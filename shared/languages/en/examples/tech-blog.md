# English examples: tech-blog

Details in the stories are made up to serve as models. In real work, use the author's own story.

## Bad → good pairs

### 1. Opening

**Bad:** In the ever-evolving world of web development, managing state in React applications plays a crucial role. Let's delve into this topic together!
**Good:** Last week, one button in my React app responded two seconds late. The cause: I had put everything in one global state.

### 2. Explaining a concept

**Bad:** A cache is a temporary storage mechanism designed to accelerate data retrieval by maintaining copies of frequently accessed data.
**Good:** A cache is a saved copy of data you use often. Next time you need it, the system takes the copy instead of computing it again.

### 3. Personal opinion

**Bad:** It can be said that the adoption of TypeScript brings a number of significant benefits throughout the software development lifecycle.
**Good:** Since I switched to TypeScript, my editor flags type mistakes as I type. I no longer wait until runtime to find out.

### 4. What you learned

**Bad:** Through this experience, we can draw many valuable lessons about the importance of planning.
**Good:** I lost a whole afternoon because I skipped a ten-minute plan before coding. I do not skip that step anymore.

### 5. Vague advice

**Bad:** We should always pay close attention to code quality to ensure the long-term sustainability of the project.
**Good:** Set one rule: no merge while a test is red. This rule saved me three times last month.

### 6. Admitting a limit

**Bad:** While this solution may have certain limitations, overall it provides relatively good results.
**Good:** This solution can't handle a network drop halfway through. I haven't found a simpler fix yet.

### 7. Cutting the cause

(The brief: the timeout grew from 30 to 120 seconds, the jam stayed, and each batch still read 50,000 records.)

**Bad:** Raising the timeout did not fix the jam.
**Good:** Raising the timeout did not fix the jam. Each batch still read 50,000 records, so a longer wait only gave the same slow read more time.
**Fault:** The claim stands alone. The reader cannot see why the change failed.
**Fix:** Keep the sentence that links cause, change and result.

### 8. Slogan headings and catchy labels

**Bad:** `## The hidden cost of convenience`
**Good:** `## Why shared state slowed the form`

## Complete sample post

````markdown
# One shared React context made our settings form lag by 1,800 ms

Typing one letter into our settings form took 1,800 ms to show up. All 40 inputs read from one shared React context, so each keystroke re-rendered every one of them, plus a live preview. I moved the state into each form, and the same keystroke now takes 12 ms.

## How the page got there

The page started with 4 fields. I put them in one context because I didn't want to pass props through three levels of components. It was convenient, so every new setting went to the same place. Two months later the page had 40 inputs, three date pickers and the preview.

None of us felt the lag, because our test accounts had almost nothing to preview. A QA colleague opened a copy of a real account, typed a name and sent us the screen recording.

## The name check was fast

I suspected the server first. The week before, we had added a check that sends a request each time the name changes, so a slow request seemed like the obvious answer. But in the Network tab, every request came back in under 80 ms, and with the check turned off the letter took just as long. I had spent two hours on it.

## Why `React.memo` didn't help

Then I recorded one keystroke in the React DevTools Profiler. Shortened, it looked like this:

```text
Keystroke in "name": 1,800 ms
  SettingsPreview   1,310 ms
  DatePicker x3       380 ms
  40 inputs           110 ms
```

Only the name had changed, so I wrapped the other components in `React.memo`. It skips a component when its props stay the same, which was the case here. The next recording showed 1,790 ms.

What I had missed is that `React.memo` only compares props. A component that calls `useContext` renders again whenever the context value changes, and ours was a new object on every keystroke:

```jsx
setSettings({ ...settings, name: e.target.value });
```

All 44 components read that object, so all 44 rendered.

## What we changed

Each form now keeps its own draft and writes to the shared context only on save:

```jsx
function ProfileForm({ saved, onSave }) {
  const [draft, setDraft] = useState(saved);
  return (
    <form onSubmit={(e) => { e.preventDefault(); onSave(draft); }}>
      <input
        value={draft.name}
        onChange={(e) => setDraft({ ...draft, name: e.target.value })}
      />
    </form>
  );
}
```

The preview reads the draft of the open form, 300 ms after the user stops typing. On the same copied account, a keystroke went from 1,800 ms to 12 ms.

## What it cost, and what is still open

The change took a day. The preview now lags behind the text by those 300 ms, and two people have asked me if it was broken. The email and notification forms also have to agree before a save, so their parent component compares the two drafts. That is about 60 lines I would rather not have.

I haven't tested the page on a slow phone yet. The date pickers are still the slowest part when their own form renders, and I don't know why.
````

## Your own samples

<!-- Paste a passage you wrote and like. Add Bad / Good pairs from posts the AI wrote badly. -->
