import { useEffect, useState } from "react";
import { ArrowRight, Compass, Library, Plus, RefreshCw } from "lucide-react";
import { createSample, getPracticeSet, getPracticeSets } from "./api";
import PracticeSet from "./components/PracticeSet";
import PracticeSetList from "./components/PracticeSetList";
import CourseLibrary from "./components/CourseLibrary";
import GenerateForm from "./components/GenerateForm";

function App() {
    const [view, setView] = useState("Home");
    const [sets, setSets] = useState([]);
    const [current, setCurrent] = useState(null);
    const [courseFilter, setCourseFilter] = useState("all");
    const [generationTarget, setGenerationTarget] = useState(null);
    const [busy, setBusy] = useState(true);
    const [error, setError] = useState("");

    const [revision, setRevision] = useState(0);

    function refresh() {
        setError("");
        setBusy(true);
        setRevision(value => value + 1);
    }

    useEffect(() => {
        const controller = new AbortController();
        getPracticeSets(controller.signal)
            .then(rows => setSets(rows.sort((a, b) => b.id - a.id)))
            .catch(() => {
                if (!controller.signal.aborted) setError("Couldn’t load your library. Check that the API is running.");
            })
            .finally(() => {
                if (!controller.signal.aborted) setBusy(false);
            });
        return () => controller.abort();
    }, [revision]);

    function navigate(page) {
        setView(page);
        window.scrollTo(0, 0);
    }

    function start(set) {
        setCurrent(set);
        navigate("Practice");
    }

    function openGenerator(target = null) {
        setGenerationTarget(target);
        navigate("Create");
    }

    async function open(id) {
        setBusy(true);
        setError("");
        try {
            if (id) {
                start(await getPracticeSet(id));
            } else {
                const data = await createSample();
                start(data.practice_set);
                refresh();
                return;
            }
        } catch {
            setError("Couldn’t open this set. Check the connection and try again.");
        }
        setBusy(false);
    }

    const sample = sets.find(set => set.course === "Linear algebra · Sample" && set.start_page == null);
    const latest = sets.find(set => set.id !== sample?.id);
    const home = view === "Home";
    return (
        <>
            <header>
                <nav>
                    <button className="brand" onClick={() => navigate("Home")}>
                        <Compass size={30} />CoursePilot
                    </button>
                    {["Home", "Library"].map(page =>
                        <button key={page} aria-current={view === page ? "page" : undefined}
                            onClick={() => navigate(page)}>{page}</button>
                    )}
                    <button className="primary" onClick={() => openGenerator()}>
                        <Plus size={18}/>New set
                    </button>
                </nav>
            </header>
            <main>
                {error && <div className="notice" role="alert">{error}
                    <button onClick={refresh}><RefreshCw size={15}/>Retry</button>
                </div>}
                {view === "Create" ? (
                    <GenerateForm target={generationTarget} onGenerated={set => { start(set); refresh(); }} />
                ) : view === "Practice" ? (
                    <PracticeSet practiceSet={current} onExit={() => navigate("Library")} />
                ) : view === "Library" && !busy ? (
                    <CourseLibrary sets={sets} filter={courseFilter} setFilter={setCourseFilter}
                        onReview={start} onGenerate={openGenerator} onSelected={open} onAssigned={(id, courseId) =>
                        setSets(previous => previous.map(set => set.id === id ? { ...set, course_id: courseId } : set))
                    }/>
                ) : (
                    <>
                        {home && <section className="hero">
                            <div className="graph" aria-hidden="true"><i/><i/><i/></div>
                            <div className="eyebrow">{latest ? "Latest practice set" : "Sample session · 3 questions"}</div>
                            <h1>{latest?.course ?? "Linear algebra"}</h1>
                            <p>{latest ? "Work through your latest questions and mark what needs another look." : "Practice projections, linear independence and eigenvalues with worked solutions."}</p>
                            <button disabled={busy || Boolean(error)} onClick={() => open(latest?.id ?? sample?.id)}>
                                {latest ? "Practice now" : "Start sample"} <ArrowRight size={18}/>
                            </button>
                        </section>}
                        <div className="section-title">
                            <h2>{home ? "Recent practice sets" : "Your library"}</h2>
                            {latest && home && <button disabled={busy} onClick={() => open(sample?.id)}>Start sample</button>}
                            {home && sets.length > 3 && <button onClick={() => navigate("Library")}>
                                <Library size={18}/>View all ({sets.length})
                            </button>}
                        </div>
                        {busy ? <p role="status">Loading practice sets…</p> :
                            <PracticeSetList sets={home ? sets.slice(0, 3) : sets} onSelected={open}/>}
                    </>
                )}
            </main>
        </>
    );
}

export default App;
