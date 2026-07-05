# Experiments

- First we extracted pipelines from workshop version
- Limit bird ds2 to 100
- Add each new stage to the pipeline to measure its effect
- Finally, we end up with the base pipeline as follows:
  AddResd,
  RankSchemaResd,
  AddFilteredSchema,
  DetectValues,
  LinkValues,
  LinkSchema,
  LinkExplicitRefs,
  LinkDbId,
  AddSymbolTable,
  AddSymbolicSchemaWorkshop,
  AddSymbolicQuestionWorkshop,
  GenerateSymbolicSqlWithLocalExplain,
  UnmaskInstructions,
  ConstructSql,
  ExecuteConcreteSql,
  RepairSQL,
  FixInvalidColumnReferences,
  MatchLiteralsWithQuestion,
  FixLiterals,
  PickSql,
  CalcExecAcc,
  Snapshot,

- Next, we added gold links to the pipeline, and compated the results with direct llm gpt4.1 mini
- The reason for each error is extracted
- Next, we extracted gold schema for each question to see the effect of bad resd
- Then we added several improvements to the pipeline, fixing some resd outputs, the focus was on moving instructions
  more
- toward llm
- Pipeline v2, gold schema links, fixed resd outputs:
  AddResd,
  RankSchemaResd,
  AddFilteredSchema,
  SlmTableFilter,
  AddFilteredSchemaSlm,
  AddSymbolTable,
  AddSymbolicSchemaWorkshop,
  AddSymbolicQuestionWorkshop,
  TmpLlmGen,
  UnmaskTmpLlmOutput,
  GenerateSymbolicInstructionsExtra,
  UnmaskInstructions,
  ConstructSql,
  ConstructSqlNoQuestion,
  ExecuteConcreteSql,
  RepairSQL,
  FixInvalidColumnReferences,
  MatchLiteralsWithQuestion,
  FixLiterals,
  AddDistinct,
  PickSql,
  CalcExecAcc,
  Snapshot,

- The result was fixing 22 out of 48 errors
- Next we focused on fixing the remaining 22 errors
- The goal is to get llm accuracy, with gold schema links and gold resd output
- With the next pipline version with fixes, we got EA = LLM
  AddResd,
  RankSchemaResd,
  AddFilteredSchema,
  SlmTableFilter,
  AddFilteredSchemaSlm,
  AddSymbolTable,
  AddSymbolicSchemaWorkshop,
  AddSymbolicQuestionWorkshop,
  LlmJoinHint,
  unmask_symbolic_output("symbolic_join_hint", "join_hint"),
  GenerateSymbolicInstructionsExtra,
  UnmaskInstructions,
  ConstructSql,
  ConstructSqlNoQuestion,
  ExecuteConcreteSql,
  RepairSQL,
  FixInvalidColumnReferences,
  MatchLiteralsWithQuestion,
  FixEqLiterals,
  AddDistinct,
  PickSql,
  CalcExecAcc,
  CalcExecAccConc,
  Snapshot,

- Next, we focused on including the linking step
- We have 4 steps for linking
- We start by adding each, and trying to make each achieve high recall