"use client";

import React, { useState, useEffect } from 'react';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "@/components/ui/select";
import { Textarea } from "@/components/ui/textarea";
import { Checkbox } from "@/components/ui/checkbox";
import { Badge } from "@/components/ui/badge";
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs";
import { Loader2, BookOpen, FileText, Search, Download, Settings } from "lucide-react";
import { Alert, AlertDescription } from "@/components/ui/alert";

interface TechnologyDomain {
  value: string;
  label: string;
  description: string;
}

const technologyDomains: TechnologyDomain[] = [
  { value: "ai_ml", label: "AI & Machine Learning", description: "Artificial intelligence, machine learning, neural networks" },
  { value: "blockchain", label: "Blockchain", description: "Distributed systems, cryptography, decentralized applications" },
  { value: "cybersecurity", label: "Cybersecurity", description: "Information security, threat analysis, security best practices" },
  { value: "cloud_computing", label: "Cloud Computing", description: "Cloud platforms, architectures, DevOps practices" },
  { value: "iot", label: "IoT", description: "Internet of Things, connected devices, sensors" },
  { value: "quantum_computing", label: "Quantum Computing", description: "Quantum mechanics, quantum algorithms" },
  { value: "edge_computing", label: "Edge Computing", description: "Distributed computing, edge architectures" },
  { value: "ar_vr", label: "AR/VR", description: "Augmented Reality, Virtual Reality, immersive technologies" },
  { value: "robotics", label: "Robotics", description: "Robotic systems, automation, intelligent machines" },
  { value: "biotech", label: "Biotechnology", description: "Biological systems, genetic engineering" },
  { value: "green_tech", label: "Green Technology", description: "Sustainable technologies, environmental solutions" },
  { value: "fintech", label: "Financial Technology", description: "Digital finance, payment systems, fintech innovations" },
  { value: "general", label: "General Technology", description: "General technology education and content" }
];

interface ContentCreationForm {
  topic: string;
  domain: string;
  contentType: string;
  searchDepth: number;
  includeExamples: boolean;
  includeCode: boolean;
  slideDuration: number;
  includeExercises: boolean;
  includeExampleSlides: boolean;
}

interface GeneratedContent {
  content: any;
  presentation: any;
  references: any;
  statistics: any;
  metadata: any;
}

export default function ContentCreationPage() {
  const [form, setForm] = useState<ContentCreationForm>({
    topic: "",
    domain: "ai_ml",
    contentType: "workshop",
    searchDepth: 5,
    includeExamples: true,
    includeCode: true,
    slideDuration: 5,
    includeExercises: true,
    includeExampleSlides: true
  });

  const [isGenerating, setIsGenerating] = useState(false);
  const [generatedContent, setGeneratedContent] = useState<GeneratedContent | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [activeTab, setActiveTab] = useState("input");

  const handleInputChange = (field: keyof ContentCreationForm, value: any) => {
    setForm(prev => ({ ...prev, [field]: value }));
  };

  const handleGenerateContent = async () => {
    if (!form.topic.trim()) {
      setError("Please enter a topic");
      return;
    }

    setIsGenerating(true);
    setError(null);

    try {
      const response = await fetch('/api/v1/content/workshop', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          topic: form.topic,
          domain: form.domain,
          content_type: form.contentType,
          search_depth: form.searchDepth,
          include_examples: form.includeExamples,
          include_code: form.includeCode,
          slide_duration: form.slideDuration,
          include_exercises: form.includeExercises,
          include_example_slides: form.includeExampleSlides
        }),
      });

      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`);
      }

      const result = await response.json();
      setGeneratedContent(result);
      setActiveTab("content");
    } catch (err) {
      setError(err instanceof Error ? err.message : 'An error occurred');
    } finally {
      setIsGenerating(false);
    }
  };

  const exportContent = (format: string) => {
    if (!generatedContent) return;

    let data: string;
    let filename: string;
    let mimeType: string;

    if (format === 'json') {
      data = JSON.stringify(generatedContent, null, 2);
      filename = `${form.topic.replace(/\s+/g, '_')}_content.json`;
      mimeType = 'application/json';
    } else if (format === 'markdown') {
      // Convert to markdown format
      data = `# ${form.topic}\n\n## Content\n\n${JSON.stringify(generatedContent.content, null, 2)}`;
      filename = `${form.topic.replace(/\s+/g, '_')}_content.md`;
      mimeType = 'text/markdown';
    } else {
      return;
    }

    const blob = new Blob([data], { type: mimeType });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = filename;
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
    URL.revokeObjectURL(url);
  };

  return (
    <div className="container mx-auto p-6 max-w-6xl">
      <div className="mb-8">
        <h1 className="text-3xl font-bold mb-2">Content Creation Studio</h1>
        <p className="text-muted-foreground">
          Create comprehensive workshop content with AI-powered research and slide generation
        </p>
      </div>

      <Tabs value={activeTab} onValueChange={setActiveTab} className="w-full">
        <TabsList className="grid w-full grid-cols-4">
          <TabsTrigger value="input">Input</TabsTrigger>
          <TabsTrigger value="content" disabled={!generatedContent}>Content</TabsTrigger>
          <TabsTrigger value="slides" disabled={!generatedContent}>Slides</TabsTrigger>
          <TabsTrigger value="references" disabled={!generatedContent}>References</TabsTrigger>
        </TabsList>

        <TabsContent value="input" className="space-y-6">
          <Card>
            <CardHeader>
              <CardTitle className="flex items-center gap-2">
                <BookOpen className="h-5 w-5" />
                Content Generation Settings
              </CardTitle>
              <CardDescription>
                Configure your content generation parameters
              </CardDescription>
            </CardHeader>
            <CardContent className="space-y-6">
              <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                <div className="space-y-2">
                  <Label htmlFor="topic">Topic *</Label>
                  <Input
                    id="topic"
                    placeholder="e.g., Introduction to Machine Learning"
                    value={form.topic}
                    onChange={(e) => handleInputChange('topic', e.target.value)}
                  />
                </div>

                <div className="space-y-2">
                  <Label htmlFor="domain">Technology Domain</Label>
                  <Select value={form.domain} onValueChange={(value) => handleInputChange('domain', value)}>
                    <SelectTrigger>
                      <SelectValue placeholder="Select a domain" />
                    </SelectTrigger>
                    <SelectContent>
                      {technologyDomains.map((domain) => (
                        <SelectItem key={domain.value} value={domain.value}>
                          <div>
                            <div className="font-medium">{domain.label}</div>
                            <div className="text-sm text-muted-foreground">{domain.description}</div>
                          </div>
                        </SelectItem>
                      ))}
                    </SelectContent>
                  </Select>
                </div>

                <div className="space-y-2">
                  <Label htmlFor="contentType">Content Type</Label>
                  <Select value={form.contentType} onValueChange={(value) => handleInputChange('contentType', value)}>
                    <SelectTrigger>
                      <SelectValue />
                    </SelectTrigger>
                    <SelectContent>
                      <SelectItem value="workshop">Workshop</SelectItem>
                      <SelectItem value="lecture">Lecture</SelectItem>
                      <SelectItem value="tutorial">Tutorial</SelectItem>
                      <SelectItem value="overview">Overview</SelectItem>
                    </SelectContent>
                  </Select>
                </div>

                <div className="space-y-2">
                  <Label htmlFor="searchDepth">Search Depth</Label>
                  <Select value={form.searchDepth.toString()} onValueChange={(value) => handleInputChange('searchDepth', parseInt(value))}>
                    <SelectTrigger>
                      <SelectValue />
                    </SelectTrigger>
                    <SelectContent>
                      <SelectItem value="3">3 results</SelectItem>
                      <SelectItem value="5">5 results</SelectItem>
                      <SelectItem value="10">10 results</SelectItem>
                      <SelectItem value="15">15 results</SelectItem>
                    </SelectContent>
                  </Select>
                </div>
              </div>

              <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                <div className="space-y-4">
                  <Label>Content Options</Label>
                  <div className="space-y-3">
                    <div className="flex items-center space-x-2">
                      <Checkbox
                        id="includeExamples"
                        checked={form.includeExamples}
                        onCheckedChange={(checked) => handleInputChange('includeExamples', checked)}
                      />
                      <Label htmlFor="includeExamples">Include practical examples</Label>
                    </div>
                    <div className="flex items-center space-x-2">
                      <Checkbox
                        id="includeCode"
                        checked={form.includeCode}
                        onCheckedChange={(checked) => handleInputChange('includeCode', checked)}
                      />
                      <Label htmlFor="includeCode">Include code snippets</Label>
                    </div>
                  </div>
                </div>

                <div className="space-y-4">
                  <Label>Slide Options</Label>
                  <div className="space-y-3">
                    <div className="flex items-center space-x-2">
                      <Checkbox
                        id="includeExercises"
                        checked={form.includeExercises}
                        onCheckedChange={(checked) => handleInputChange('includeExercises', checked)}
                      />
                      <Label htmlFor="includeExercises">Include exercise slides</Label>
                    </div>
                    <div className="flex items-center space-x-2">
                      <Checkbox
                        id="includeExampleSlides"
                        checked={form.includeExampleSlides}
                        onCheckedChange={(checked) => handleInputChange('includeExampleSlides', checked)}
                      />
                      <Label htmlFor="includeExampleSlides">Include example slides</Label>
                    </div>
                  </div>
                </div>
              </div>

              <div className="space-y-2">
                <Label htmlFor="slideDuration">Slide Duration (minutes)</Label>
                <Select value={form.slideDuration.toString()} onValueChange={(value) => handleInputChange('slideDuration', parseInt(value))}>
                  <SelectTrigger>
                    <SelectValue />
                  </SelectTrigger>
                  <SelectContent>
                    <SelectItem value="3">3 minutes</SelectItem>
                    <SelectItem value="5">5 minutes</SelectItem>
                    <SelectItem value="7">7 minutes</SelectItem>
                    <SelectItem value="10">10 minutes</SelectItem>
                  </SelectContent>
                </Select>
              </div>

              {error && (
                <Alert variant="destructive">
                  <AlertDescription>{error}</AlertDescription>
                </Alert>
              )}

              <Button
                onClick={handleGenerateContent}
                disabled={isGenerating || !form.topic.trim()}
                className="w-full"
              >
                {isGenerating ? (
                  <>
                    <Loader2 className="mr-2 h-4 w-4 animate-spin" />
                    Generating Content...
                  </>
                ) : (
                  <>
                    <BookOpen className="mr-2 h-4 w-4" />
                    Generate Content
                  </>
                )}
              </Button>
            </CardContent>
          </Card>
        </TabsContent>

        <TabsContent value="content" className="space-y-6">
          {generatedContent && (
            <Card>
              <CardHeader>
                <CardTitle className="flex items-center justify-between">
                  <span>Generated Content</span>
                  <div className="flex gap-2">
                    <Button variant="outline" size="sm" onClick={() => exportContent('json')}>
                      <Download className="mr-2 h-4 w-4" />
                      Export JSON
                    </Button>
                    <Button variant="outline" size="sm" onClick={() => exportContent('markdown')}>
                      <FileText className="mr-2 h-4 w-4" />
                      Export Markdown
                    </Button>
                  </div>
                </CardTitle>
                <CardDescription>
                  AI-generated content with {generatedContent.content.sections?.length || 0} sections
                </CardDescription>
              </CardHeader>
              <CardContent className="space-y-6">
                <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                  <div className="text-center p-4 bg-muted rounded-lg">
                    <div className="text-2xl font-bold">{generatedContent.statistics?.content_sections || 0}</div>
                    <div className="text-sm text-muted-foreground">Sections</div>
                  </div>
                  <div className="text-center p-4 bg-muted rounded-lg">
                    <div className="text-2xl font-bold">{generatedContent.statistics?.total_references || 0}</div>
                    <div className="text-sm text-muted-foreground">References</div>
                  </div>
                  <div className="text-center p-4 bg-muted rounded-lg">
                    <div className="text-2xl font-bold">{generatedContent.statistics?.total_slides || 0}</div>
                    <div className="text-sm text-muted-foreground">Slides</div>
                  </div>
                </div>

                <div className="space-y-4">
                  <h3 className="text-lg font-semibold">Summary</h3>
                  <p className="text-muted-foreground">{generatedContent.content.summary}</p>
                </div>

                <div className="space-y-4">
                  <h3 className="text-lg font-semibold">Key Insights</h3>
                  <div className="flex flex-wrap gap-2">
                    {generatedContent.content.key_insights?.map((insight: string, index: number) => (
                      <Badge key={index} variant="secondary">{insight}</Badge>
                    ))}
                  </div>
                </div>

                <div className="space-y-4">
                  <h3 className="text-lg font-semibold">Content Sections</h3>
                  <div className="space-y-4">
                    {generatedContent.content.sections?.map((section: any, index: number) => (
                      <Card key={index}>
                        <CardHeader>
                          <CardTitle className="text-lg">{section.title}</CardTitle>
                        </CardHeader>
                        <CardContent>
                          <p className="text-muted-foreground mb-4">{section.content}</p>
                          
                          {section.key_points && section.key_points.length > 0 && (
                            <div className="mb-4">
                              <h4 className="font-semibold mb-2">Key Points:</h4>
                              <ul className="list-disc list-inside space-y-1">
                                {section.key_points.map((point: string, pointIndex: number) => (
                                  <li key={pointIndex} className="text-sm">{point}</li>
                                ))}
                              </ul>
                            </div>
                          )}

                          {section.examples && section.examples.length > 0 && (
                            <div className="mb-4">
                              <h4 className="font-semibold mb-2">Examples:</h4>
                              <ul className="list-disc list-inside space-y-1">
                                {section.examples.map((example: string, exampleIndex: number) => (
                                  <li key={exampleIndex} className="text-sm">{example}</li>
                                ))}
                              </ul>
                            </div>
                          )}
                        </CardContent>
                      </Card>
                    ))}
                  </div>
                </div>
              </CardContent>
            </Card>
          )}
        </TabsContent>

        <TabsContent value="slides" className="space-y-6">
          {generatedContent && (
            <Card>
              <CardHeader>
                <CardTitle className="flex items-center justify-between">
                  <span>Workshop Slides</span>
                  <div className="flex gap-2">
                    <Button variant="outline" size="sm">
                      <Download className="mr-2 h-4 w-4" />
                      Export PPTX
                    </Button>
                    <Button variant="outline" size="sm">
                      <FileText className="mr-2 h-4 w-4" />
                      Export HTML
                    </Button>
                  </div>
                </CardTitle>
                <CardDescription>
                  {generatedContent.presentation.slides?.length || 0} slides, {generatedContent.presentation.total_duration || 0} minutes total
                </CardDescription>
              </CardHeader>
              <CardContent className="space-y-6">
                <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
                  <div className="text-center p-4 bg-muted rounded-lg">
                    <div className="text-2xl font-bold">{generatedContent.presentation.slides?.length || 0}</div>
                    <div className="text-sm text-muted-foreground">Total Slides</div>
                  </div>
                  <div className="text-center p-4 bg-muted rounded-lg">
                    <div className="text-2xl font-bold">{generatedContent.presentation.total_duration || 0}</div>
                    <div className="text-sm text-muted-foreground">Minutes</div>
                  </div>
                  <div className="text-center p-4 bg-muted rounded-lg">
                    <div className="text-2xl font-bold">
                      {generatedContent.presentation.slides?.filter((s: any) => s.slide_type === 'content').length || 0}
                    </div>
                    <div className="text-sm text-muted-foreground">Content Slides</div>
                  </div>
                  <div className="text-center p-4 bg-muted rounded-lg">
                    <div className="text-2xl font-bold">
                      {generatedContent.presentation.slides?.filter((s: any) => s.slide_type === 'exercise').length || 0}
                    </div>
                    <div className="text-sm text-muted-foreground">Exercise Slides</div>
                  </div>
                </div>

                <div className="space-y-4">
                  <h3 className="text-lg font-semibold">Slide Preview</h3>
                  <div className="space-y-4">
                    {generatedContent.presentation.slides?.map((slide: any, index: number) => (
                      <Card key={index} className="border-l-4 border-l-blue-500">
                        <CardHeader>
                          <CardTitle className="text-lg flex items-center justify-between">
                            <span>Slide {slide.order}: {slide.title}</span>
                            <Badge variant="outline">{slide.slide_type}</Badge>
                          </CardTitle>
                          <CardDescription>
                            Duration: {slide.duration_minutes} minutes
                          </CardDescription>
                        </CardHeader>
                        <CardContent>
                          <div className="prose max-w-none">
                            <p className="text-muted-foreground mb-4">{slide.content}</p>
                            
                            {slide.key_points && slide.key_points.length > 0 && (
                              <div className="mb-4">
                                <h4 className="font-semibold mb-2">Key Points:</h4>
                                <ul className="list-disc list-inside space-y-1">
                                  {slide.key_points.map((point: string, pointIndex: number) => (
                                    <li key={pointIndex} className="text-sm">{point}</li>
                                  ))}
                                </ul>
                              </div>
                            )}

                            {slide.suggested_visuals && slide.suggested_visuals.length > 0 && (
                              <div>
                                <h4 className="font-semibold mb-2">Suggested Visuals:</h4>
                                <div className="flex flex-wrap gap-2">
                                  {slide.suggested_visuals.map((visual: string, visualIndex: number) => (
                                    <Badge key={visualIndex} variant="secondary">{visual}</Badge>
                                  ))}
                                </div>
                              </div>
                            )}
                          </div>
                        </CardContent>
                      </Card>
                    ))}
                  </div>
                </div>
              </CardContent>
            </Card>
          )}
        </TabsContent>

        <TabsContent value="references" className="space-y-6">
          {generatedContent && (
            <Card>
              <CardHeader>
                <CardTitle className="flex items-center justify-between">
                  <span>References & Sources</span>
                  <Button variant="outline" size="sm">
                    <Search className="mr-2 h-4 w-4" />
                    Search References
                  </Button>
                </CardTitle>
                <CardDescription>
                  {generatedContent.references.collection.references?.length || 0} references captured
                </CardDescription>
              </CardHeader>
              <CardContent className="space-y-6">
                <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                  <div className="text-center p-4 bg-muted rounded-lg">
                    <div className="text-2xl font-bold">{generatedContent.references.statistics?.total_references || 0}</div>
                    <div className="text-sm text-muted-foreground">Total References</div>
                  </div>
                  <div className="text-center p-4 bg-muted rounded-lg">
                    <div className="text-2xl font-bold">{generatedContent.references.statistics?.total_collections || 0}</div>
                    <div className="text-sm text-muted-foreground">Collections</div>
                  </div>
                  <div className="text-center p-4 bg-muted rounded-lg">
                    <div className="text-2xl font-bold">
                      {generatedContent.references.collection.references?.filter((r: any) => r.source_type === 'academic').length || 0}
                    </div>
                    <div className="text-sm text-muted-foreground">Academic Sources</div>
                  </div>
                </div>

                <div className="space-y-4">
                  <h3 className="text-lg font-semibold">Reference Collection</h3>
                  <div className="space-y-4">
                    {generatedContent.references.collection.references?.map((reference: any, index: number) => (
                      <Card key={index}>
                        <CardHeader>
                          <CardTitle className="text-lg">{reference.title}</CardTitle>
                          <CardDescription className="flex items-center gap-2">
                            <Badge variant="outline">{reference.source_type}</Badge>
                            <span>Relevance: {Math.round(reference.relevance_score * 100)}%</span>
                          </CardDescription>
                        </CardHeader>
                        <CardContent>
                          <p className="text-muted-foreground mb-4">{reference.content_summary}</p>
                          <a 
                            href={reference.url} 
                            target="_blank" 
                            rel="noopener noreferrer"
                            className="text-blue-600 hover:underline text-sm"
                          >
                            {reference.url}
                          </a>
                        </CardContent>
                      </Card>
                    ))}
                  </div>
                </div>
              </CardContent>
            </Card>
          )}
        </TabsContent>
      </Tabs>
    </div>
  );
}