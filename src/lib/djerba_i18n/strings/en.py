STRINGS: dict[str, str] = {

    # report header
    'header.title':          'Genomic Variant Annotation',
    'header.sample':         'Sample',
    'header.cancer_type':    'Cancer type',
    'header.annotated':      'Annotated variants',
    'header.kb':             'Knowledge base',

    # evidence legend
    'legend.title':          'Evidence levels',
    'legend.fda':            'FDA Approved',
    'legend.standard':       'Standard of care',
    'legend.clinical_3a':    'Clinical evidence',
    'legend.clinical_3b':    'Clinical evidence',
    'legend.preclin':        'Preclinical',
    'legend.resist_app':     'Resistance (Approved)',
    'legend.resist_inv':     'Resistance (Investig.)',

    # section titles
    'section.snv':           'SNV / Indels',
    'section.cna':           'Copy Number Alterations (CNA)',
    'section.fusion':        'Gene Fusions',
    'section.visual':        'Visual Summary',
    'section.patient_info':  'Patient and physician',
    'section.summary':       'Results summary',
    'section.gene_info':     'Gene descriptions',
    'section.treatment':     'Treatment options',

    # table column headers
    'col.gene':              'Gene',
    'col.variant':           'Variant',
    'col.oncogenic':         'Oncogenic',
    'col.effect':            'Effect',
    'col.level':             'Level',
    'col.therapies':         'Therapies',
    'col.alteration':        'Alteration',
    'col.fusion':            'Fusion',
    'col.summary':           'Summary',
    'col.source':            'Source',
    'col.biomarker':         'Biomarker',
    'col.genes':             'Gene(s)',
    'col.treatments':        'Treatment(s)',
    'col.protein':           'Protein',
    'col.type':              'Type',
    'col.depth':             'Depth',

    # patient information
    'patient.name':           'Patient name:',
    'patient.dob':            'Date of birth:',
    'patient.sex':            'Genetic sex:',
    'patient.requester_email':'Requester email:',
    'patient.licence':        'Physician licence:',
    'patient.physician':      'Physician:',
    'patient.phone':          'Physician phone:',
    'patient.hospital':       'Physician hospital:',

    # treatment options
    'treatment.summary_intro':      'The analysis identified',
    'treatment.summary_approved':   'option(s) matching an FDA-approved and/or NCCN-recommended biomarker,',
    'treatment.summary_investig':   'option(s) indicating investigational therapies, and',
    'treatment.summary_prognostic': 'option(s) indicating NCCN-listed biomarkers.',
    'treatment.approved_title':     'FDA-approved and/or NCCN-recommended biomarker:',
    'treatment.investig_title':     'Investigational therapies:',
    'treatment.prognostic_title':   'NCCN-listed biomarker:',

    # empty state
    'empty.variants':        'No annotated variants found.',

    # chart titles and labels
    'chart.level_dist':      'Evidence level\ndistribution',
    'chart.variant_types':   'Variants by type',
    'chart.oncogenicity':    'Oncogenic status',
    'chart.count':           'Variants',
    'chart.total':           'Total',
    'chart.annotated':       'Annotated',
    'chart.no_level':        'No level',
    'chart.undetermined':    'Undetermined',

    # case overview
    'case_overview.title':               'Case Overview',
    'case_overview.assay':               'Assay:',
    'case_overview.primary_cancer':      'Primary cancer:',
    'case_overview.biopsy_site':         'Site of biopsy/surgery:',
    'case_overview.study':               'Study:',
    'case_overview.patient_study_id':    'Patient Study ID:',
    'case_overview.patient_lims_id':     'Patient LIMS ID:',
    'case_overview.tumour_sample_id':    'Tumour Sample ID:',
    'case_overview.plasma_sample_id':    'Plasma Sample ID:',
    'case_overview.requisition_approved':'Requisition Approved:',
    'case_overview.blood_sample_id':     'Blood Sample ID:',
    'case_overview.report_date':         'Date Report Prepared:',
    'case_overview.report_id':           'Report ID:',

    # snv / indel
    'snv_indel.title':         'SNVs and in/dels',
    'snv_indel.detected':      'somatic mutation(s) were detected in exonic or splice regions,',
    'snv_indel.coding':        'of which',
    'snv_indel.coding_end':    'impacted a coding sequence,',
    'snv_indel.oncogenic':     'and',
    'snv_indel.oncogenic_end': 'corresponded to an oncogenic mutation, as defined by OncoKB.',
    'snv_indel.chr_legend':    'Chromosome and cytoband',
    'snv_indel.expr_legend':   'Expression Percentile for gene mRNA, or NA if comparison data is not available',
    'snv_indel.loh_legend':    'Loss of heterozygosity',

    # copy number variation
    'cnv.title':        'Copy Number Variation',
    'cnv.pga_intro':    'The percent genome altered (PGA) was',
    'cnv.pga_suffix':   '%.',
    'cnv.genes_subject':'cancer gene(s) were subject to copy number variation,',
    'cnv.oncogenic':    'of which',
    'cnv.oncogenic_end':'corresponded to an oncogenic alteration, as defined by OncoKB.',
    'cnv.gains_note':   'Regions with large copy number gains (≥ 6 CN) marked as ▲ in plot below.',
    'cnv.expr_legend':  'Expression Percentile for gene mRNA, or NA if comparison data is not available',

    # fusions
    'fusion.title':             'FUSIONS AND STRUCTURAL VARIANTS',
    'fusion.genes_subject':     'cancer gene(s) were subject to rearrangement.',
    'fusion.oncogenic':         'fusion(s) were oncogenic according to OncoKB and',
    'fusion.nccn':              'rearrangement(s) appeared in the NCCN biomarker compendium.',
    'fusion.col_rearrangement': 'Rearrangement',
    'fusion.col_frame':         'CDS Frame',
    'fusion.col_effect':        'Mutation Effect',
    'fusion.col_actionability': 'Actionability',

    # genomic landscape
    'landscape.title':                 'Genomic Landscape',
    'landscape.tmb_intro':             'Tumour Mutation Burden (TMB) was',
    'landscape.tmb_per_mb':            'coding mutations per Mb',
    'landscape.tmb_mutations':         'mutations',
    'landscape.tmb_percentile':        'percentile of the pan-cancer cohort and classified it as',
    'landscape.tmb_cancer_percentile': 'This TMB placed the tumour in the',
    'landscape.tmb_cancer_cohort':     'percentile of the',
    'landscape.tmb_cancer_suffix':     'cohort.',
    'landscape.msi_intro':             'The microsatellite status was',
    'ctdna.title':                     'ctDNA Eligibility',
    'ctdna.intro':                     'This tumour had',
    'ctdna.candidates':                'candidate somatic SNVs genome-wide, making the sample',
    'ctdna.assay':                     "for OICR's plasma WGS cfDNA assay (minimum of 4,000 SNVs required).",
    'ctdna.unavailable_intro':         "ctDNA eligibility for OICR's plasma WGS cfDNA assay is",
    'ctdna.unavailable_reason':        ': the candidate somatic SNV count was not available.',
    'landscape.hrd_intro':             'This sample shows signatures consistent with',
    'landscape.col_biomarker':         'Biomarker',
    'landscape.col_call':              'Call',
    'landscape.col_score':             'Score & Confidence',

}
