
# Execution Containers in Rosetta ETL

## Overview
Execution containers are dynamic MongoDB collections created during process execution.
They follow the naming pattern `_<identifier>` where identifier can be:
- Structure name (e.g., `_CustomerData`)
- Process ID (e.g., `_process_5eb450ec9718c439444f13bf`)
- Component ID with type (e.g., `_transform_60a12b3c4d5e6f789`)

## Container Types

### 1. Structure Execution Containers (`_<structureName>`)
- Created when processing structured data
- Example: `_CustomerData`, `_OrderDetails`
- Contains records conforming to the structure schema

### 2. Process Execution Containers (`_process_<id>`)
- Created for overall process execution
- Tracks execution state and metadata
- Example: `_process_5eb450ec9718c439444f13bf`

### 3. Component-Specific Containers
- **Transform**: `_transform_<id>` - Results of transformations
- **Filter**: `_filter_<id>` - Filtered data subsets
- **Sort**: `_sort_<id>` - Sorted data with indexes
- **Join**: `_join_<id>` - Results of join operations
- **Clustering**: `_cluster_<id>` - Grouped/aggregated data
- **Split**: `_split_<id>` - Split data results

### 4. Temporary Containers (`_temp_<id>`)
- Used for intermediate processing
- Automatically cleaned up after execution

## Key Properties

### Package ID (`_packageId`)
- Unique identifier for execution instance
- Links all containers from same execution
- Used for tracking and debugging

### Indexes
- Sort containers create indexes: `SORT_<id>`
- Format: `{ field1: 1, field2: -1, _packageId: 1 }`
- Improves query performance

## Lifecycle

1. **Creation**: Container created at component execution start
2. **Population**: Data loaded/generated into container
3. **Processing**: Data transformed/filtered/manipulated
4. **Consumption**: Other components read the data
5. **Persistence**: Some containers persist for debugging
6. **Cleanup**: Temporary containers deleted after execution

## Usage Patterns

### Pipeline Pattern
```
_LoadedData -> _TransformedData -> _FilteredData -> _FinalOutput
```

### Fork-Join Pattern
```
_MainData -> (_Branch1, _Branch2) -> _JoinedResult
```

### Stage Pattern
```
_RawData -> _CleanedData -> _ValidatedData -> _EnrichedData
```

## MongoDB Operations

### Creating Container
```javascript
db.createCollection("_CustomerData")
```

### Adding Package ID Index
```javascript
db._CustomerData.createIndex({ _packageId: 1 })
```

### Querying Execution Data
```javascript
db._CustomerData.find({ _packageId: "exec_12345" })
```

## Best Practices

1. Always include `_packageId` for execution tracking
2. Create appropriate indexes for sort/filter operations
3. Clean up temporary containers after execution
4. Use meaningful structure names for containers
5. Monitor container sizes for performance

