STRINGS: dict[str, str] = {

    # en-tête du rapport
    'header.title':          'Annotation des variants génomiques',
    'header.sample':         'Échantillon',
    'header.cancer_type':    'Type de cancer',
    'header.annotated':      'Variants annotés',
    'header.kb':             'Base de connaissances',

    # légende des niveaux de preuve
    'legend.title':          'Niveaux de preuve',
    'legend.fda':            'Approuvé FDA',
    'legend.standard':       'Soins standard',
    'legend.clinical_3a':    'Preuve clinique',
    'legend.clinical_3b':    'Preuve clinique',
    'legend.preclin':        'Préclinique',
    'legend.resist_app':     'Résistance (approuvé)',
    'legend.resist_inv':     'Résistance (investig.)',

    # titres de sections
    'section.snv':           'SNV / Indels',
    'section.cna':           'Altérations du nombre de copies (CNA)',
    'section.fusion':        'Fusions géniques',
    'section.visual':        'Résumé visuel',
    'section.patient_info':  'Patient et médecin',
    'section.summary':       'Résumé des résultats',
    'section.gene_info':     'Descriptions des gènes',
    'section.treatment':     'Options<br>thérapeutiques',

    # en-têtes des colonnes
    'col.gene':              'Gène',
    'col.variant':           'Variant',
    'col.oncogenic':         'Oncogénique',
    'col.effect':            'Effet',
    'col.level':             'Niveau',
    'col.therapies':         'Thérapies',
    'col.alteration':        'Altération',
    'col.fusion':            'Fusion',
    'col.summary':           'Résumé',
    'col.source':            'Source',
    'col.biomarker':         'Biomarqueur',
    'col.genes':             'Gène(s)',
    'col.treatments':        'Traitement(s)',
    'col.protein':           'Protéine',
    'col.type':              'Type',
    'col.depth':             'Profondeur',

    # renseignements patient
    'patient.name':           'Nom du patient :',
    'patient.dob':            'Date de naissance :',
    'patient.sex':            'Sexe génétique :',
    'patient.requester_email':'Courriel du demandeur :',
    'patient.licence':        'N° de permis du médecin :',
    'patient.physician':      'Médecin :',
    'patient.phone':          'Téléphone du médecin :',
    'patient.hospital':       'Hôpital du médecin :',

    # options thérapeutiques
    'treatment.summary_intro':      "L'analyse a identifié",
    'treatment.summary_approved':   'option(s) correspondant à un biomarqueur approuvé par la FDA et/ou recommandé par le NCCN,',
    'treatment.summary_investig':   'option(s) indiquant des thérapies expérimentales, et',
    'treatment.summary_prognostic': 'option(s) indiquant des biomarqueurs répertoriés par le NCCN.',
    'treatment.approved_title':     'Biomarqueur approuvé FDA et/ou recommandé NCCN :',
    'treatment.investig_title':     'Thérapies expérimentales :',
    'treatment.prognostic_title':   'Biomarqueur répertorié NCCN :',

    # titres de sections du supplément
    'supplement.assay_title':        "Description de l'analyse",
    'supplement.disclaimer_title':   'Avertissement',
    'supplement.signoffs_title':     'Signatures<br>du rapport',
    'supplement.target_group_title': 'Informations sur le groupe cible',
    'supplement.appendix':           'ANNEXE',
    'supplement.actionability_title':"Définitions d'actionnabilité",
    'supplement.definitions_title':  'Définitions',
    'supplement.collated_by':        "Les résultats de l'analyse ont été compilés dans le document de rapport par",
    'supplement.report_drafted_by':  'Rapport rédigé par',
    'supplement.report_drafted_on':  'le',
    'supplement.report_signed_by':   'Rapport signé électroniquement par',
    'supplement.report_signed_on':   'le',

    # état vide
    'empty.variants':        'Aucun variant annoté trouvé.',

    # titres et étiquettes des graphiques
    'chart.level_dist':      'Distribution des\nniveaux de preuve',
    'chart.variant_types':   'Variants par type',
    'chart.oncogenicity':    'Statut oncogénique',
    'chart.count':           'Variants',
    'chart.total':           'Total',
    'chart.annotated':       'Annotés',
    'chart.no_level':        'Sans niveau',
    'chart.undetermined':    'Non déterminé',

    # aperçu du cas
    'case_overview.title':               'Aperçu du cas',
    'case_overview.assay':               'Analyse :',
    'case_overview.primary_cancer':      'Cancer primaire :',
    'case_overview.biopsy_site':         'Site de biopsie/chirurgie :',
    'case_overview.study':               'Étude :',
    'case_overview.patient_study_id':    "ID du patient dans l'étude :",
    'case_overview.patient_lims_id':     'ID LIMS du patient :',
    'case_overview.tumour_sample_id':    "ID de l'échantillon tumoral :",
    'case_overview.plasma_sample_id':    "ID de l'échantillon plasmatique :",
    'case_overview.requisition_approved':'Réquisition approuvée :',
    'case_overview.blood_sample_id':     "ID de l'échantillon sanguin :",
    'case_overview.report_date':         'Date du rapport :',
    'case_overview.report_id':           'ID du rapport :',

    # snv / indels
    'snv_indel.title':         'SNV et<br>insertions/délétions',
    'snv_indel.detected':      "mutation(s) somatique(s) ont été détectée(s) dans des régions exoniques ou d'épissage,",
    'snv_indel.coding':        'dont',
    'snv_indel.coding_end':    'ont touché une séquence codante,',
    'snv_indel.oncogenic':     'et',
    'snv_indel.oncogenic_end': 'correspondent à une mutation oncogénique, telle que définie par OncoKB.',
    'snv_indel.chr_legend':    'Chromosome et cytobande',
    'snv_indel.expr_legend':   "Percentile d'expression de l'ARNm du gène, ou NA si les données de référence ne sont pas disponibles",
    'snv_indel.loh_legend':    "Perte d'hétérozygotie",

    # variation du nombre de copies
    'cnv.title':        'Variation du nombre de copies',
    'cnv.pga_intro':    'Le pourcentage du génome altéré (PGA) était de',
    'cnv.pga_suffix':   ' %.',
    'cnv.genes_subject':'gène(s) cancéreux ont été soumis à une variation du nombre de copies,',
    'cnv.oncogenic':    'dont',
    'cnv.oncogenic_end':'correspondent à une altération oncogénique, telle que définie par OncoKB.',
    'cnv.gains_note':   'Les régions avec de grandes amplifications du nombre de copies (≥ 6 CN) sont indiquées par ▲ dans le graphique ci-dessous.',
    'cnv.expr_legend':  "Percentile d'expression de l'ARNm du gène, ou NA si les données de référence ne sont pas disponibles",

    # paysage génomique
    'landscape.title':                 'Paysage génomique',
    'landscape.tmb_intro':             'Le taux de mutations tumorales (TMT) était de',
    'landscape.tmb_per_mb':            'mutations codantes par Mb',
    'landscape.tmb_mutations':         'mutations',
    'landscape.tmb_percentile':        'percentile de la cohorte pancancéreuse, et le classe comme',
    'landscape.tmb_cancer_percentile': 'Ce TMT a placé la tumeur au',
    'landscape.tmb_cancer_cohort':     'percentile de la cohorte',
    'landscape.tmb_cancer_suffix':     '.',
    'landscape.msi_intro':             'Le statut des microsatellites était',
    'landscape.hrd_intro':             'Cet échantillon présente des signatures compatibles avec',
    'landscape.col_biomarker':         'Biomarqueur',
    'landscape.col_call':              'Résultat',
    'landscape.col_score':             'Score et niveau de confiance',

}

# Clinical metric text values produced by extract() — keyed by exact English string.
# Used by get_metric_text() to translate results after extract().
METRIC_TEXT: dict[str, str] = {
    # TMB
    'Tumour Mutational Burden High (TMB-H, &#8805 10 coding mutations / Mb)':
        'Fardeau mutationnel tumoral élevé (TMB-H, &#8805 10 mutations codantes / Mb)',
    'Tumour Mutational Burden Low (TMB-L, < 10 coding mutations / Mb)':
        'Fardeau mutationnel tumoral faible (TMB-L, < 10 mutations codantes / Mb)',
    # MSI
    'Microsatellite Instability High (MSI-H)':
        'Instabilité microsatellitaire élevée (MSI-H)',
    'Microsatellite Stable (MSS)':
        'Microsatellites stables (MSS)',
    'Unknown Microsatellite Instability Status':
        "Statut d'instabilité microsatellitaire inconnu",
    # HRD
    'Homologous Recombination Deficiency (HRD)':
        'Déficience en recombinaison homologue (DRH)',
    'Homologous Recombination Proficiency':
        'Compétence en recombinaison homologue',
    'Undetermined': 'Indéterminé',
    'Unknown':      'Inconnu',
    # ctDNA eligibility
    'eligible':   'éligible',
    'ineligible': 'non éligible',
}
