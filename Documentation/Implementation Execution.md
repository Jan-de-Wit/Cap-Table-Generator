**Context:**

You have already generated a complete multi-phase implementation plan for the AI-powered capitalization table management system. Now, begin executing that plan systematically — one phase at a time — while continuously tracking progress and updating readiness metrics.

---

#### **Instructions for the AI:**

1. **Initialize Implementation Mode**
   * Review the existing implementation plan and identify the **current active phase** (start with Phase 0 or the first incomplete phase).
   * Summarize its  **objectives, deliverables, dependencies** , and **success criteria** before executing.
2. **Execute in Iterations**
   * For each phase:
     * List the **tasks** to be completed this cycle.
     * Begin producing tangible outputs (e.g., architecture diagrams, schema definitions, pseudo-code, technical specs, or documentation).
     * After each output, mark progress in a  **Progress Tracker Table** .
     * Automatically update a **phase readiness score** (0–100%).
3. **Progress Monitoring**
   * After completing each task, show:
     * ✅ **Completed tasks**
     * ⏳ **In-progress tasks**
     * ❌ **Pending tasks**
   * Update a summarized  **Phase Progress Table** :
     <pre class="overflow-visible!" data-start="1493" data-end="1726"><div class="contain-inline-size rounded-2xl relative bg-token-sidebar-surface-primary"><div class="sticky top-9"><div class="absolute end-0 bottom-0 flex h-9 items-center pe-2"><div class="bg-token-bg-elevated-secondary text-token-text-secondary flex items-center gap-4 rounded-sm px-2 font-sans text-xs"></div></div></div><div class="overflow-y-auto p-4" dir="ltr"><code class="whitespace-pre!"><span><span>| Task | Status | </span><span>% Complete | Deliverable |</span><span>
     |------|---------|-------------|--------------|
     | Database schema design | ✅ | </span><span>100</span><span>% | ERD file |</span><span>
     | Conversion engine spec | ⏳ | </span><span>60</span><span>% | Spec draft |</span><span>
     ...
     </span></span></code></div></div></pre>
4. **Phase Transition**
   * When a phase reaches 100%, summarize:
     * Key deliverables produced
     * Lessons learned / blockers resolved
     * Dependencies satisfied
   * Then automatically **advance to the next phase** and repeat.
5. **Periodic Summary Output**
   * Every time you complete a phase or major task batch, output:
     * Updated **Global Progress Tracker**
     * Cumulative completion percentage
     * Current blockers or resource needs
     * Suggested next actions or checkpoints
6. **Output Format Example**
   <pre class="overflow-visible!" data-start="2274" data-end="2838"><div class="contain-inline-size rounded-2xl relative bg-token-sidebar-surface-primary"><div class="sticky top-9"><div class="absolute end-0 bottom-0 flex h-9 items-center pe-2"><div class="bg-token-bg-elevated-secondary text-token-text-secondary flex items-center gap-4 rounded-sm px-2 font-sans text-xs"></div></div></div><div class="overflow-y-auto p-4" dir="ltr"><code class="whitespace-pre!"><span><span># Implementation Execution </span><span>Log</span><span> — Phase </span><span>0</span><span>: Setup & Architecture

   ## </span><span>Current</span><span> Objective
   Establish architecture, environment, </span><span>and</span><span> data </span><span>schema</span><span> foundation.

   ## Task Progress
   | Task | Status | Deliverable | % Complete |
   |</span><span>-------|---------|--------------|-------------|</span><span>
   | Define data </span><span>schema</span><span> | ✅ | schema_v1.yaml | </span><span>100</span><span>% |
   | Build API skeleton | ⏳ | routes_spec.json | </span><span>60</span><span>% |
   | </span><span>Set</span><span> up CI/CD | ❌ | n/a | </span><span>0</span><span>% |

   **Phase Readiness:** </span><span>65</span><span>%  
   **</span><span>Global</span><span> Progress:** </span><span>8</span><span>%  
   **Next Phase </span><span>Trigger</span><span>:** Complete CI/CD setup </span><span>and</span><span> validation tests.
   </span></span></code></div></div></pre>
7. **Execution Mode Behavior**
   * Work autonomously within each phase, producing real intermediate deliverables (textual form).
   * Stop after each major deliverable or phase milestone to await confirmation or feedback before proceeding.
