# E3.2-B measured resources

Windows x64 CPU, four native lanes, one Studio worker, 1,024 MiB per-process target and the accepted 1,000-entry prefix. [Worker runs](../results/e3_2_b/summary.csv) include interpreter startup, ingestion, codec, independent audits, readback, publication and shutdown. Exclude rep 0 from each principal median. Other tolerances are single size checks. The parent samples worker plus child RSS every 25 ms. Very short peaks can escape observation. The graphical process is outside this measurement.

Method | Median seconds | Sampled peak MiB | Pair count checked
---|---:|---:|---:
Historical PCS1 native shuffle |3.480|132.86|0
Historical PCS1 fast |6.384|133.58|11089
MXB1 strict |26.662|137.67|26307

Three measured strict times ranged from 26.071 to 26.688 s. E3.2-A's historical 3.878 s covers a different workload and run environment. Current strict execution costs 4.18× the matched historical-policy time. No speed improvement is claimed. Full native PX calls consume only about 0.52 s internally. Repeated Python Fraction audits, candidate rebuilds and signed source verification dominate the increased cost.

Nested times in seconds for the strict job include median candidate preparation through temporary output 19.910, classification and projection 0.139, compression calls including Python rechecks 7.342, escape framing 0.051 and serialization 0.00134. Readback was 4.387 including decode 0.234, Arb supported checks 0.734, signed pair loop 0.112 and subset comparisons 0.167. These subscopes overlap parent timers. The [ablation](../results/e3_2_b/ablation.csv) separately times ingestion including two streaming passes, original projection and schema checks at 1.650 s in the single combined pass. A [separate hot-loop probe](../results/e3_2_b/logs/muon_time.csv) measured 2.24 ms median for 80 derived muon Cartesian and canonical preparations.

Exploratory ablations ran once each and some overlapped build or regression work. Use them for file sizes and coverage. Only principal Studio configurations have repeated worker-level performance evidence. The portfolio row sums its two search passes for wall time. Other component fields describe the winner. The GUI defaults to the existing backend. Select Optimized persistent hybrid and four native threads for the measured mixed path.
