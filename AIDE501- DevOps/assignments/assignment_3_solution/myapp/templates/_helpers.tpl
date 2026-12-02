{{/* Base name for every resource: the release name, unless overridden. */}}
{{- define "myapp.fullname" -}}
{{- default .Release.Name .Values.fullnameOverride | trunc 50 | trimSuffix "-" -}}
{{- end -}}

{{/* Labels put on every resource. */}}
{{- define "myapp.labels" -}}
helm.sh/chart: {{ printf "%s-%s" .Chart.Name .Chart.Version }}
app.kubernetes.io/instance: {{ .Release.Name }}
app.kubernetes.io/part-of: campus-events
app.kubernetes.io/managed-by: {{ .Release.Service }}
{{- end -}}

{{/* Selector labels for one component: include "myapp.selector" (list . "backend") */}}
{{- define "myapp.selector" -}}
{{- $root := index . 0 -}}
app.kubernetes.io/instance: {{ $root.Release.Name }}
app.kubernetes.io/name: {{ index . 1 }}
{{- end -}}

{{- define "myapp.configName" -}}{{ include "myapp.fullname" . }}-config{{- end -}}
{{- define "myapp.secretName" -}}{{ include "myapp.fullname" . }}-secrets{{- end -}}
