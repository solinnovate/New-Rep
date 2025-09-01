# Expected Data Structure for Training Sheet Processor

## Source Tabs Structure

### Trainings 2020-2024 (Example)
Each training tab should have this structure:

| Row Label | Training Column 1 | Training Column 2 | Training Column 3 |
|-----------|-------------------|-------------------|-------------------|
| Topic     | "Soil Management" | "Crop Rotation"   | "Pest Control"    |
| Instructor| "John Smith"      | "Jane Doe"        | "Bob Wilson"      |
| Date      | "2020-03-15"      | "2020-04-20"      | "2020-05-10"      |
| Location  | "Farm A, Farm B"  | "Farm C"          | "Farm D, Farm E"  |
| Farmer001 | P                 | P                 | P                 |
| Farmer002 | P                 |                   | P                 |
| Farmer003 |                   | P                 |                   |
| Summary   | 2                 | 2                 | 2                 |

## Reference Tabs Structure

### farmers
| farmercode | farmergroup |
|------------|-------------|
| Farmer001  | Group A     |
| Farmer002  | Group B     |
| Farmer003  | Group A     |

### farmer_groups
| location | farmergroup |
|----------|-------------|
| Farm A   | Group A     |
| Farm B   | Group B     |
| Farm C   | Group C     |

## Output Tabs Structure

### target_activitytypes
| name | code | prefix_skip |
|------|------|-------------|
| Soil Management | SOILMGMT | 1 |
| Crop Rotation | CROPROT | 2 |
| Pest Control | PESTCTRL | 3 |

### target_activities
| activityTypeCode | date | operator | location | shortCode | prefix_skip |
|------------------|------|----------|----------|-----------|-------------|
| SOILMGMT | 2020-03-15 | John Smith | Farm A | SOILMGMT_1 | 1 |
| SOILMGMT | 2020-03-15 | John Smith | Farm B | SOILMGMT_1 | 1 |
| CROPROT | 2020-04-20 | Jane Doe | Farm C | CROPROT_2 | 2 |
| PESTCTRL | 2020-05-10 | Bob Wilson | Farm D | PESTCTRL_3 | 3 |
| PESTCTRL | 2020-05-10 | Bob Wilson | Farm E | PESTCTRL_3 | 3 |

### target_activitybeneficiary
| activityCode | beneficiaryCode | farmergroupCode | shortCode |
|--------------|-----------------|-----------------|-----------|
| SOILMGMT_1 | Farmer001 | Group A | SOILMGMT_1_Farmer001 |
| SOILMGMT_1 | Farmer002 | Group B | SOILMGMT_1_Farmer002 |
| CROPROT_2 | Farmer001 | Group A | CROPROT_2_Farmer001 |
| CROPROT_2 | Farmer003 | Group A | CROPROT_2_Farmer003 |
| PESTCTRL_3 | Farmer001 | Group A | PESTCTRL_3_Farmer001 |
| PESTCTRL_3 | Farmer002 | Group B | PESTCTRL_3_Farmer002 |

## Key Points

1. **P** in participant rows indicates attendance
2. **Multiple locations** create separate activity records
3. **Farmer groups** are looked up from both farmer and location mappings
4. **Codes** are auto-generated from topic names (first letters of words)
5. **Summary rows** with 0 participants are skipped
6. **Dates** are formatted as YYYY-MM-DD
7. **Multiple instructors** - only first one is used
8. **Multiple dates** - only first one is used
