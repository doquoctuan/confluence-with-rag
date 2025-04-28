import { Card, CardContent, CardDescription, CardFooter, CardHeader, CardTitle } from "@/components/ui/card"
import { Badge } from "@/components/ui/badge"
import { Accordion, AccordionContent, AccordionItem, AccordionTrigger } from "@/components/ui/accordion"
import { FileText, Info } from "lucide-react"

export default function SearchResults({ results }) {
  const { query, answer, sources } = results

  return (
    <div className="space-y-6">
      <Card>
        <CardHeader>
          <CardTitle>Answer</CardTitle>
          <CardDescription>Generated from our knowledge base for: "{query}"</CardDescription>
        </CardHeader>
        <CardContent>
          <div className="prose prose-sm dark:prose-invert max-w-none">
            {answer ? (
              answer.split("\n").map((paragraph, i) => <p key={i}>{paragraph}</p>)
            ) : (
              <p>No answer available.</p>
            )}
          </div>
        </CardContent>
        <CardFooter className="border-t pt-4">
          <div className="flex items-center text-sm text-muted-foreground">
            <Info className="mr-2 h-4 w-4" />
            This answer was generated based on {sources.length} document{sources.length !== 1 ? "s" : ""}
          </div>
        </CardFooter>
      </Card>

      <div className="space-y-4">
        <h2 className="text-xl font-semibold">Source Documents</h2>
        <p className="text-sm text-muted-foreground">The following documents were used to generate the answer above</p>

        <Accordion type="single" collapsible className="w-full">
          {sources.map((source, index) => (
            <AccordionItem key={index} value={`source-${index}`}>
              <AccordionTrigger className="hover:no-underline">
                <div className="flex items-start text-left">
                  <FileText className="mr-2 h-5 w-5 flex-shrink-0 mt-0.5" />
                  <div>
                    <div className="font-medium">{source.title}</div>
                    <div className="text-sm text-muted-foreground flex items-center gap-2 mt-1">
                      <Badge variant="outline" className="font-normal">
                        Relevance: {Math.round(source.similarity * 100)}%
                      </Badge>
                    </div>
                  </div>
                </div>
              </AccordionTrigger>
              <AccordionContent>
                <div className="rounded-md bg-muted p-4 text-sm">
                  <p className="whitespace-pre-wrap">{source.snippet}</p>
                </div>
                {source.url && (
                  <div className="mt-2">
                    <a
                      href={source.url}
                      target="_blank"
                      rel="noopener noreferrer"
                      className="text-sm text-primary hover:underline inline-flex items-center"
                    >
                      View in Confluence
                    </a>
                  </div>
                )}
              </AccordionContent>
            </AccordionItem>
          ))}
        </Accordion>
      </div>
    </div>
  )
}
